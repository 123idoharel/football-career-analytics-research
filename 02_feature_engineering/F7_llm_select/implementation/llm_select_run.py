# -*- coding: utf-8 -*-
"""LLM SELECT -- LLM-Score and LLM-Rank over the approved candidate pools.

Approved configuration (2026-12-22): 5 repetitions of LLM-Score and 5 of
LLM-Rank, Haiku only, NO LLM-Seq.

Faithful to Jeong/Lipton/Ravikumar (TMLR 2025) and `github.com/taekb/llm-select`
in the parts that define the method:
  * LLM-Score -- one call per feature, JSON {reasoning, score}, score in [0,1],
    parsed from text (not logprobs), repetitions averaged with nanmean
  * LLM-Rank  -- one call per unit, a complete ordering, "do not exclude any
    features", repetitions combined by Borda WITHIN the method only
  * no cross-method aggregation, no stopping rule, no fixed k

Documented adaptations:
  A1 descriptions instead of bare names (section 10.1) -- our names are vendor
     labels and agent identifiers, not self-describing concepts
  A2 the ranking is returned as INDICES into the numbered list rather than as
     names: exact lookup instead of fuzzy matching, and ~2x fewer output tokens
  A3 no temperature is sent -- Claude Haiku 5.5 rejects any temperature with a
     400, so the paper's temperature-0 greedy decoding cannot be reproduced

SECTION 10.2 -- the selector is DATA-FREE. No prompt built here contains an
observation, a target value, a gain, a correlation or any other
target-conditioned statistic. `assert_data_free` enforces it on every prompt
before the prompt may leave the process.

CREDENTIALS: delegated entirely to malmas_adapter.llm, which reads
MALMAS_ANTHROPIC_API_KEY (or a hidden prompt), passes it explicitly to the
client, scrubs it from the environment and never records it. ANTHROPIC_API_KEY
is never read or written, so Claude Code's own authentication is untouched.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from malmas_adapter import llm as llmmod                      # noqa: E402
from malmas_adapter.llm import Budget, ClaudeAdapter          # noqa: E402
from export_for_selection import OBJ_CODE, SET_CODE, OUT      # noqa: E402

ROOT = OUT / 'selection' / 'llm_select'
DATA = ROOT / 'data'
RESULTS = ROOT / 'results'
N_REPS = 5
WORKERS = 8

TASK = {
 'classification_A':
    "Predict a footballer's eventual career level -- Regular, Elite or "
    "Superstar -- from what is known about them at a fixed prediction cutoff. "
    "The outcome is measured over a FIXED later window (seasons 6 to 10 of the "
    "player's record), identically for every player regardless of how much "
    "history is available at the cutoff.",
 'classification_B':
    "Predict a footballer's eventual career level -- Regular, Elite or "
    "Superstar -- from what is known about them at a fixed prediction cutoff. "
    "The outcome is measured over a ROLLING window that begins immediately "
    "after each player's own cutoff.",
 'market_value':
    "Predict the change in a footballer's transfer market value over the next "
    "one, two and three years, expressed as a logarithmic growth rate relative "
    "to their value at the prediction cutoff. A single feature set must serve "
    "all three horizons.",
 # destination_performance is position-specific: the outcome set differs by
 # position, so the task sentence is completed by `dp_outcome_sentence` from
 # the cell's own target list. See `dp_task` below.
 'destination_performance':
    "Predict how a footballer will perform AFTER TRANSFERRING TO A NEW CLUB. "
    "The prediction is made at the moment of the move, before the player has "
    "played a single match for the destination club. The outcome is the "
    "player's own on-pitch output in the destination spell, measured as this "
    "set of per-90 and percentage metrics:%s"
    "A SINGLE feature set must serve ALL of these outcome metrics together. "
    "Judge each candidate on how useful it is likely to be across the whole "
    "set, not for any one metric on its own.",
}
SETTING = {
 'single': "Each row is one player-season observed at the prediction cutoff. "
           "No career history is available in this setting.",
 'multi':  "Each row is one player observed at a prediction cutoff, with "
           "between two and five consecutive prior seasons of history. "
           "Features ending in '_s1' are measured in the cutoff season; "
           "features without a season suffix summarise the available history, "
           "however deep it is.",
}
#: destination_performance rows are TRANSFERS, not player-seasons, so the
#: generic SETTING text would misdescribe the unit of observation.
SETTING_DP = {
 'single': "Each row is one completed transfer. The features describe the "
           "player and their circumstances in the single season immediately "
           "before the move; no earlier career history is available in this "
           "setting.",
 'multi':  "Each row is one completed transfer, with between two and five "
           "consecutive prior seasons of the player's record before the move. "
           "Features ending in '_s1' are measured in the season immediately "
           "before the move; features without a season suffix either "
           "summarise the available history, however deep it is, or describe "
           "the move itself.",
}
POSITION = {'GK': 'goalkeepers', 'DEF': 'defenders',
            'MID': 'midfielders', 'FWD': 'forwards'}

#: Cache of per-cell target lists, read once from the shared INPUT
#: SPECIFICATION. Only the NAMES of the outcome quantities are used, and the
#: `y_` column prefix is stripped before anything reaches a prompt: the
#: prediction task is what the method is required to state, the column is data.
_SPEC_TARGETS: dict = {}


def cell_targets(key: str) -> list:
    if not _SPEC_TARGETS:
        from malmas_adapter import paths                      # noqa: WPS433
        spec = paths.load_specification()
        for k, v in spec['cells'].items():
            _SPEC_TARGETS[k] = list(v['targets'])
    return _SPEC_TARGETS[key]


def dp_outcome_sentence(key: str) -> str:
    """The destination outcome set, named as football quantities."""
    names = [t[2:] if t.startswith('y_') else t for t in cell_targets(key)]
    return (chr(10) + chr(10)
            + chr(10).join('  - ' + n for n in names) + chr(10) + chr(10))

SCORE_SYSTEM = (
 "You are an expert football analyst and data scientist advising on feature "
 "selection for a predictive model. You judge how useful a proposed input "
 "feature is likely to be for a stated prediction task, using professional "
 "football knowledge. You never see any data, any outcome or any statistic; "
 "you reason only from what the feature measures.")

RANK_SYSTEM = (
 "You are an expert football analyst and data scientist advising on feature "
 "selection for a predictive model. You rank proposed input features by how "
 "useful each is likely to be for a stated prediction task, using professional "
 "football knowledge. You never see any data, any outcome or any statistic; "
 "you reason only from what each feature measures.")

#: Section 10.2 guard. Matches only TARGET-CONDITIONED leakage, never ordinary
#: football vocabulary: "passing accuracy" and "duel success" are what the
#: features measure, and an earlier word-level guard rejected 22 of 124
#: legitimate descriptions for containing "accuracy". The real risks are a gain
#: value, a model performance metric, a correlation with the outcome, or a
#: target column name.
FORBIDDEN = re.compile(
    r'final_class'
    r'|y_[123]'
    r'|gain\s*[:=]|gain of|gain was'
    r'|(?:roc[- ]?auc|auroc|rmse|mae|r-squared|r\^2)'
    r'|correlat\w*\s+(?:with|to)\s+the\s+(?:target|outcome|label)'
    r'|(?:observed|actual|true)\s+(?:outcome|target|label|class)'
    r'|feature importance|shap',
    re.I)


#: Per-unit guard, built from the cell's OWN specification rather than from a
#: literal list. `FORBIDDEN` above hard-codes stage 1's target columns
#: (`final_class`, `y_1..y_3`); destination_performance has six to ten target
#: columns per position and a 42-column prohibited block of destination
#: outcome-period fields. Rather than extend a literal, each prompt is checked
#: against the exact column names its own cell declares.
#:
#: Only names containing an underscore are used. The prohibited block includes
#: the bare word `weight`, and rejecting every description that says "weighted"
#: or "the weight of recent seasons" would discard legitimate football prose --
#: the same false-positive failure that an earlier word-level guard produced.
#: Bare words are still caught structurally, by `assert_no_outcome_columns` in
#: build_candidate_datasets.py, which refuses the column itself.
_UNIT_FORBIDDEN: dict = {}


def unit_forbidden(key: str):
    if key not in _UNIT_FORBIDDEN:
        from malmas_adapter import paths                      # noqa: WPS433
        spec = paths.load_specification()['cells'][key]
        names = set(spec['targets']) | set(spec.get('prohibited') or [])
        names = sorted((n for n in names if '_' in n), key=len, reverse=True)
        _UNIT_FORBIDDEN[key] = re.compile(
            r'(?<![A-Za-z0-9_])(?:%s)(?![A-Za-z0-9_])'
            % '|'.join(re.escape(n) for n in names)) if names else None
    return _UNIT_FORBIDDEN[key]


def assert_data_free(text: str, where: str, key: str = None) -> None:
    """Refuse to send a prompt carrying target-conditioned information."""
    hit = FORBIDDEN.search(text or '')
    if hit:
        raise AssertionError(
            'section 10.2 violation: prompt for %s contains the '
            'target-conditioned term %r' % (where, hit.group(0)))
    if key:
        pat = unit_forbidden(key)
        hit = pat.search(text or '') if pat else None
        if hit:
            raise AssertionError(
                'section 10.2 violation: prompt for %s names %r, a target or '
                'prohibited outcome column of %s' % (where, hit.group(0), key))


def assert_descriptions_data_free(feats) -> None:
    """Structural guarantee, stronger than scanning prose.

    A prompt is assembled ONLY from the TASK/SETTING/POSITION constants in this
    module plus `feature` and `description`. This asserts the description table
    carries no evaluation column at all, so a gain cannot reach a prompt even
    if the prose guard were to miss it.
    """
    banned = {'gain', 'auc', 'rmse', 'score', 'rank', 'importance',
              'performance', 'target', 'y_1', 'y_2', 'y_3', 'final_class'}
    present = banned & {c.lower() for c in feats.columns}
    if present:
        raise AssertionError(
            'section 10.2: the description table exposes %s' % sorted(present))


def unit_dir(key: str) -> Path:
    o, p, st = key.split('/')
    return DATA / OBJ_CODE[o] / (p + '_' + SET_CODE[st])


def result_dir(key: str) -> Path:
    o, p, st = key.split('/')
    return RESULTS / OBJ_CODE[o] / (p + '_' + SET_CODE[st])


def header(key: str) -> str:
    o, p, st = key.split('/')
    if o == 'destination_performance':
        task = TASK[o] % dp_outcome_sentence(key)
        setting = SETTING_DP[st]
    else:
        task, setting = TASK[o], SETTING[st]
    return ('TASK\n%s\n\nPOPULATION\nThe model is fitted for %s only. %s'
            % (task, POSITION[p], setting))


# ----------------------------------------------------------------- prompts
def score_prompt(key: str, feature: str, description: str):
    user = (
        '%s\n\nCANDIDATE FEATURE\nName: %s\nDescription: %s\n\n'
        'How useful is this feature likely to be for the task above?\n'
        'Answer with a JSON object and nothing else:\n'
        '{"reasoning": "<one or two sentences>", "score": <number between '
        '0 and 1>}\n'
        'Use 0.0 for a feature of no use and 1.0 for a feature of the highest '
        'possible use. Use the full range; do not cluster your answers.'
        % (header(key), feature, description))
    assert_data_free(user, key + ' score/' + feature, key)
    return SCORE_SYSTEM, user


def rank_prompt(key: str, feats: pd.DataFrame):
    lines = ['%d. %s -- %s' % (i + 1, r['feature'], r['description'])
             for i, (_, r) in enumerate(feats.iterrows())]
    n = len(lines)
    user = (
        '%s\n\nCANDIDATE FEATURES (%d)\n%s\n\n'
        'Rank all %d features from most useful to least useful for the task '
        'above. Do not exclude any features in the ranking.\n'
        'Answer with a JSON object and nothing else:\n'
        '{"ranking": [<index of the most useful>, ..., <index of the least '
        'useful>]}\n'
        'The ranking must be a permutation of the integers 1 to %d, each '
        'appearing exactly once. Output the indices only, not the names.'
        % (header(key), n, chr(10).join(lines), n, n))
    assert_data_free(user, key + ' rank', key)
    return RANK_SYSTEM, user


# ----------------------------------------------------------------- parsing
def _json_blob(text: str):
    t = (text or '').strip()
    if t.startswith('```'):
        t = re.sub(r'^```[a-zA-Z]*\s*|\s*```$', '', t).strip()
    a, b = t.find('{'), t.rfind('}')
    if a < 0 or b <= a:
        raise ValueError('no JSON object in response: %r' % t[:200])
    return json.loads(t[a:b + 1])


def parse_score(text: str) -> dict:
    obj = _json_blob(text)
    s = float(obj['score'])
    if not (0.0 <= s <= 1.0):
        raise ValueError('score %r outside [0, 1]' % s)
    return {'score': s, 'reasoning': str(obj.get('reasoning', ''))[:600]}


def parse_rank(text: str, n: int) -> dict:
    obj = _json_blob(text)
    raw = obj['ranking'] if isinstance(obj, dict) else obj
    order, seen, dupes, out_of_range = [], set(), [], []
    for v in raw:
        try:
            i = int(v)
        except (TypeError, ValueError):
            continue
        if not (1 <= i <= n):
            out_of_range.append(i); continue
        if i in seen:
            dupes.append(i); continue
        seen.add(i); order.append(i)
    missing = [i for i in range(1, n + 1) if i not in seen]
    return {'ranking': order, 'unranked': missing, 'duplicates': dupes,
            'out_of_range': out_of_range,
            'complete': not missing, 'returned': len(raw)}


NL = chr(10)


def _numbered(feats):
    return NL.join('%d. %s -- %s' % (i + 1, r['feature'], r['description'])
                   for i, (_, r) in enumerate(feats.iterrows()))


def retry_rank_prompt(key, feats, order, missing):
    """Attempt 2: the same task, but told exactly what went wrong.

    Resending the identical prompt is what failed in the live pilot: the
    model dropped indices 67 and 107 of 167 and, asked again with no
    feedback, dropped two again. Naming the omissions makes it a different
    request rather than a coin flip re-tossed.
    """
    names = list(feats['feature'])
    n = len(names)
    omitted = ', '.join('%d (%s)' % (i, names[i - 1]) for i in missing[:20])
    user = (
        '%s' + NL + NL + 'CANDIDATE FEATURES (%d)' + NL + '%s' + NL + NL
        + 'A previous attempt at this ranking was REJECTED: it returned only '
        + '%d of the %d required indices. These were missing: %s.' + NL
        + 'Rank all %d features from most useful to least useful for the '
        + 'task above. Every missing index must appear, placed where it '
        + 'genuinely belongs on merit, not grouped together and not pushed '
        + 'to the end.' + NL
        + 'Answer with a JSON object and nothing else:' + NL
        + '{"ranking": [<index of the most useful>, ..., <index of the '
        + 'least useful>]}' + NL
        + 'The ranking must contain exactly %d integers, a permutation of 1 '
        + 'to %d, each appearing exactly once. Count them before answering.'
        ) % (header(key), n, _numbered(feats), len(order), n, omitted, n,
             n, n)
    assert_data_free(user, key + ' rank-retry', key)
    return RANK_SYSTEM, user


def repair_rank_prompt(key, feats, order, missing):
    """Constrained repair: place each omitted feature INTO the ranking.

    Reached only when two full-ranking attempts both came back short. The
    model is shown the ranking it produced and asked where each omitted
    feature belongs. Nothing is appended to the bottom and nothing is
    treated as less important by default: the position is a judgement the
    model makes, exactly as it did for every other feature.
    """
    names = list(feats['feature'])
    desc = dict(zip(feats['feature'], feats['description']))
    ranked = NL.join('%d. %s' % (i + 1, names[j - 1])
                     for i, j in enumerate(order))
    miss = NL.join('- %s -- %s' % (names[i - 1], desc[names[i - 1]])
                   for i in missing)
    user = (
        '%s' + NL + NL + 'An existing ranking of %d features, most useful '
        + 'first:' + NL + '%s' + NL + NL
        + 'The following %d feature(s) were left out of that ranking and '
        + 'must now be placed:' + NL + '%s' + NL + NL
        + 'For each one, give the position it should occupy in the ranking '
        + 'above, judged on how useful it is for the task compared with the '
        + 'features already ranked. Position 1 means it becomes the most '
        + 'useful of all; position %d means it is inserted immediately '
        + 'after the feature currently at position %d. Judge each on merit; '
        + 'do not default to the end of the list.' + NL
        + 'Answer with a JSON object and nothing else:' + NL
        + '{"placements": [{"feature": "<exact name>", "position": '
        + '<integer>, "reasoning": "<one sentence>"}]}'
        ) % (header(key), len(order), ranked, len(missing), miss,
             len(order) + 1, len(order))
    assert_data_free(user, key + ' rank-repair', key)
    return RANK_SYSTEM, user


def apply_placements(order, missing, placements, names):
    """Insert each omitted index at the position the model chose.

    Returns (order, unplaced). A feature the model did not place, or placed
    unparseably, is NOT inserted: it is reported, so the caller fails rather
    than quietly appending it.
    """
    by_name = {names[i - 1]: i for i in missing}
    placed = []
    for p in placements or []:
        name = str(p.get('feature', '')).strip()
        if name not in by_name:
            continue
        try:
            pos = int(p['position'])
        except (KeyError, TypeError, ValueError):
            continue
        placed.append((max(1, min(pos, len(order) + 1)), by_name.pop(name)))
    for pos, idx in sorted(placed, key=lambda x: -x[0]):
        order = order[:pos - 1] + [idx] + order[pos - 1:]
    return order, sorted(by_name.values())

# ------------------------------------------------------------------ runner
class Runner:
    def __init__(self, budget, offline=False, max_rank_tokens=8000):
        self._lock = threading.Lock()
        mock = self._mock if offline else None
        self.offline = offline
        self.score_llm = ClaudeAdapter(budget=budget, effort='low',
                                       max_tokens=700, mock_responder=mock)
        self.rank_llm = ClaudeAdapter(budget=budget, effort='low',
                                      max_tokens=max_rank_tokens,
                                      mock_responder=mock)
        self.budget = budget
        self.calls = 0

    def _mock(self, system, prompt, scope):
        """Offline responder. Reproduces the LIVE pilot failure on purpose.

        The first full-ranking attempt drops two indices, exactly as Haiku
        did on market_value/MID/multi; the informed retry still drops one;
        the constrained repair then places it. One offline run therefore
        exercises all three stages and the permutation acceptance test.
        """
        rnd = random.Random()
        if 'placements' in prompt:
            tail = prompt.split('must now be placed:')[-1]
            out = []
            for ln in tail.splitlines():
                ln = ln.strip()
                if ln.startswith('- ') and ' -- ' in ln:
                    out.append({'feature': ln[2:].split(' -- ')[0],
                                'position': rnd.randint(1, 40),
                                'reasoning': 'offline mock placement.'})
                if len(out) >= 8:
                    break
            return json.dumps({'placements': out})
        m = re.search('permutation of 1 to ([0-9]+)', prompt)
        if m is None:
            m = re.search('permutation of the integers 1 to ([0-9]+)', prompt)
        if m:
            n = int(m.group(1))
            idx = list(range(1, n + 1))
            rnd.shuffle(idx)
            drop = 1 if 'REJECTED' in prompt else 2
            if n > drop + 2:
                for _ in range(drop):
                    idx.pop(rnd.randrange(len(idx)))
            return json.dumps({'ranking': idx})
        return json.dumps({'reasoning': 'offline mock response.',
                           'score': round(rnd.uniform(0, 1), 3)})
    def _call(self, llm, system, user, scope):
        with self._lock:
            self.calls += 1
        llmmod.set_scope(scope)
        return llm.generate_response(None, None, None, system, user, None)

    # ---- one repetition of LLM-Score over one unit
    def score_unit(self, key, feats, rep, out_path):
        got, errs, t0 = {}, [], time.time()

        def one(row):
            sysp, user = score_prompt(key, row['feature'], row['description'])
            txt = self._call(self.score_llm, sysp, user,
                             'score|%s|r%d' % (key, rep))
            return row['feature'], parse_score(txt)

        with ThreadPoolExecutor(max_workers=WORKERS) as ex:
            futs = {ex.submit(one, r): r['feature']
                    for _, r in feats.iterrows()}
            for f in as_completed(futs):
                try:
                    name, val = f.result()
                    got[name] = val
                except Exception as exc:                       # noqa: BLE001
                    errs.append({'feature': futs[f], 'error': repr(exc)[:300]})
        rec = {'unit': key, 'method': 'score', 'repetition': rep,
               'model': self.score_llm.model, 'offline': self.offline,
               'n_candidates': len(feats), 'n_scored': len(got),
               'errors': errs, 'scores': got,
               'elapsed_s': round(time.time() - t0, 2),
               'workers': WORKERS,
               'sec_per_call_wall': round((time.time() - t0)
                                          / max(1, len(feats)), 3),
               'written_at': time.strftime('%Y-%m-%dT%H:%M:%S')}
        out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1),
                            encoding='utf-8')
        return rec

    # ---- one repetition of LLM-Rank over one unit
    def rank_unit(self, key, feats, rep, out_path):
        """Produce a COMPLETE ranking, or fail loudly.

        Three escalating stages, because the live pilot showed that a plain
        re-send of the same prompt reproduces the same omission:
          1. the ranking prompt
          2. a retry that names the omitted features and demands they be
             placed on merit
          3. a constrained repair that shows the model its own ranking and
             asks where each omitted feature belongs
        Nothing is ever appended to the bottom. If a feature still has no
        position after stage 3 the repetition is recorded as incomplete and
        the gate fails on it.
        """
        names = list(feats['feature'])
        n = len(names)
        t0 = time.time()
        attempts, order, missing, err, raw_tail = [], [], list(range(1, n + 1)), None, ''
        stage_used = 'none'

        for stage in ('initial', 'informed_retry'):
            if stage == 'initial':
                sysp, user = rank_prompt(key, feats)
            else:
                sysp, user = retry_rank_prompt(key, feats, order, missing)
            try:
                txt = self._call(self.rank_llm, sysp, user,
                                 'rank|%s|r%d' % (key, rep))
                raw_tail = (txt or '')[-400:]
                parsed = parse_rank(txt, n)
                order, missing = parsed['ranking'], parsed['unranked']
                attempts.append({'stage': stage, 'ranked': len(order),
                                 'unranked': len(missing),
                                 'duplicates': len(parsed['duplicates']),
                                 'out_of_range': len(parsed['out_of_range']),
                                 'returned': parsed['returned']})
                stage_used = stage
                if parsed['complete']:
                    err = None
                    break
                err = 'incomplete after %s: %d unranked' % (stage, len(missing))
            except Exception as exc:
                err = repr(exc)[:300]
                attempts.append({'stage': stage, 'error': err})

        placements = []
        if missing and order:
            try:
                sysp, user = repair_rank_prompt(key, feats, order, missing)
                txt = self._call(self.rank_llm, sysp, user,
                                 'repair|%s|r%d' % (key, rep))
                obj = _json_blob(txt)
                placements = obj.get('placements') or []
                order, unplaced = apply_placements(order, missing, placements,
                                                   names)
                attempts.append({'stage': 'constrained_repair',
                                 'placed': len(missing) - len(unplaced),
                                 'unplaced': len(unplaced)})
                missing = unplaced
                stage_used = 'constrained_repair'
                err = None if not missing else (
                    'repair left %d unplaced' % len(missing))
            except Exception as exc:
                err = 'repair failed: ' + repr(exc)[:260]
                attempts.append({'stage': 'constrained_repair', 'error': err})

        # the only acceptance test: an exact permutation of 1..n
        complete = (sorted(order) == list(range(1, n + 1)))
        if not complete and not err:
            err = 'not a permutation: %d entries, %d distinct' % (
                len(order), len(set(order)))
        rec = {'unit': key, 'method': 'rank', 'repetition': rep,
               'model': self.rank_llm.model, 'offline': self.offline,
               'n_candidates': n, 'error': err, 'complete': bool(complete),
               'stage_used': stage_used, 'attempts': attempts,
               'ranking': [names[i - 1] for i in order],
               'unranked': [names[i - 1] for i in missing],
               'placements': placements,
               'elapsed_s': round(time.time() - t0, 2),
               'response_tail': raw_tail,
               'written_at': time.strftime('%Y-%m-%dT%H:%M:%S')}
        out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1),
                            encoding='utf-8')
        return rec

def units(scope: str = 'completed'):
    import selection_scope as SCOPE                           # noqa: WPS433
    return SCOPE.cells(scope)


#: The stage-1 pilot pair, kept literal so that stage 1 remains reproducible
#: exactly as it was run: the smallest unit in the study and the largest.
PILOT_COMPLETED = ('classification_A/GK/single', 'market_value/MID/multi')


def pilot_units(scope: str = 'completed'):
    """The smallest and largest unit of the scope.

    The ranking prompt is the one that can come back incomplete, and its risk
    scales with the number of candidates, so the pilot must include the
    LONGEST ordering the full run will ask for.
    """
    if scope == 'completed':
        return list(PILOT_COMPLETED)
    sized = []
    for key in units(scope):
        f = unit_dir(key) / 'descriptions.csv'
        if f.exists():
            sized.append((len(pd.read_csv(f)), key))
    if not sized:
        return []
    sized.sort()
    return sorted({sized[0][1], sized[-1][1]})


def planned_calls(scope: str, reps: int = N_REPS):
    """(score calls, rank calls) for a full run of this scope.

    Counted from the description tables that are actually on disk, so a
    partially generated stage reports what it would really cost now.
    """
    n = 0
    us = units(scope)
    for key in us:
        f = unit_dir(key) / 'descriptions.csv'
        if f.exists():
            n += len(pd.read_csv(f))
    return n * reps, len(us) * reps


def load(key):
    return pd.read_csv(unit_dir(key) / 'descriptions.csv')


def _report_throughput(produced, scope='completed'):
    """Measured latency by method, for projecting the full run."""
    want_score, want_rank = planned_calls(scope)
    sc, rk = [], []
    for rec in produced:
        try:
            j = json.loads(Path(rec['path']).read_text(encoding='utf-8'))
        except Exception:
            continue
        if rec['method'] == 'score' and j.get('elapsed_s'):
            sc.append((j['elapsed_s'], j['n_candidates']))
        elif rec['method'] == 'rank' and j.get('elapsed_s'):
            rk.append((j['elapsed_s'], len(j.get('attempts') or [1])))
    if sc:
        tot_s = sum(x for x, _ in sc); tot_n = sum(n for _, n in sc)
        per = tot_s / max(1, tot_n)
        print('  MEASURED score: %d calls in %.1f s => %.2f s/call at %d '
              'workers' % (tot_n, tot_s, per, WORKERS))
        print('           projected %s score calls: %.2f h'
              % (format(want_score, ','), want_score * per / 3600))
    if rk:
        tot = sum(x for x, _ in rk)
        per = tot / len(rk)
        print('  MEASURED rank : %d rankings in %.1f s => %.1f s each '
              '(incl. retries)' % (len(rk), tot, per))
        print('           projected %d rankings: %.2f h'
              % (want_rank, want_rank * per / 3600))

def pilot_gate(records):
    """Decide whether the pilot justifies spending the full budget.

    Every check is on persisted files re-read from disk, not on in-memory
    state, so a pass also proves the results survived being written.
    """
    checks, scores_seen, sds = [], [], []
    for rec in records:
        if rec['method'] == 'score':
            j = json.loads(Path(rec['path']).read_text(encoding='utf-8'))
            checks.append(('%s rep%d: no call errors' % (j['unit'], j['repetition']),
                           not j['errors'], '%d errors' % len(j['errors'])))
            vals = [v['score'] for v in j['scores'].values()]
            checks.append(('%s rep%d: every score parsed' % (j['unit'], j['repetition']),
                           len(vals) == j['n_candidates'],
                           '%d/%d' % (len(vals), j['n_candidates'])))
            checks.append(('%s rep%d: scores inside [0,1]' % (j['unit'], j['repetition']),
                           all(0.0 <= v <= 1.0 for v in vals), ''))
            checks.append(('%s rep%d: scores use a range' % (j['unit'], j['repetition']),
                           len(set(vals)) > 1,
                           '%d distinct of %d' % (len(set(vals)), len(vals))))
            checks.append(('%s rep%d: reasoning present' % (j['unit'], j['repetition']),
                           all((v.get('reasoning') or '').strip()
                               for v in j['scores'].values()), ''))
            scores_seen.append({k: v['score'] for k, v in j['scores'].items()})
        else:
            j = json.loads(Path(rec['path']).read_text(encoding='utf-8'))
            checks.append(('%s: ranking complete (%d candidates)'
                           % (j['unit'], j['n_candidates']),
                           bool(j['complete']),
                           j['error'] or '%d unranked' % len(j['unranked'])))
            checks.append(('%s: ranking is a permutation' % j['unit'],
                           len(set(j['ranking'])) == j['n_candidates'],
                           '%d distinct' % len(set(j['ranking']))))
    # cross-repetition agreement, per unit
    by_unit = {}
    for d in scores_seen:
        pass
    reps = {}
    for rec in records:
        if rec['method'] != 'score':
            continue
        j = json.loads(Path(rec['path']).read_text(encoding='utf-8'))
        reps.setdefault(j['unit'], []).append(
            {k: v['score'] for k, v in j['scores'].items()})
    import statistics
    for unit, lst in reps.items():
        if len(lst) < 2:
            continue
        per = [[d[k] for d in lst if k in d] for k in lst[0]]
        sd = [statistics.pstdev(v) for v in per if len(v) > 1]
        mean_sd = sum(sd) / len(sd) if sd else 0.0
        sds.append((unit, mean_sd, sum(1 for v in sd if v == 0), len(sd)))
    ok = all(c[1] for c in checks)
    print()
    print('  === PILOT GATE ===')
    for name, good, detail in checks:
        print('    %-58s %s%s' % (name[:58], 'PASS' if good else 'FAIL',
                                  (' (%s)' % detail) if detail and not good
                                  else (' (%s)' % detail if detail else '')))
    print()
    print('  --- repetition agreement (informational, not a gate) ---')
    for unit, mean_sd, identical, n in sds:
        print('    %-28s mean SD across reps %.4f; %d of %d features identical'
              % (unit, mean_sd, identical, n))
    if sds and all(x[1] == 0.0 for x in sds):
        print('    NOTE: every repetition returned an identical score. Haiku 5.5')
        print('          rejects `temperature`, so decoding may be effectively')
        print('          deterministic here and averaging 5 samples would add')
        print('          nothing. This does not invalidate the run.')
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=['offline', 'pilot', 'full'],
                    required=True)
    ap.add_argument('--max-spend', type=float, default=None)
    ap.add_argument('--max-calls', type=int, default=None)
    ap.add_argument('--reps', type=int, default=N_REPS)
    ap.add_argument('--dry', action='store_true',
                    help='force the offline mock in any mode: exercises the '
                         'pilot gate and the phase transition without an API '
                         'key and without any possibility of spend')
    ap.add_argument('--then-full', action='store_true',
                    help='after a passing pilot, run the full study in the '
                         'same process so the key is entered once')
    import selection_scope as SCOPE                           # noqa: WPS433
    SCOPE.add_scope_argument(ap)
    a = ap.parse_args()
    SCOPE.banner(a.scope)

    offline = a.mode == 'offline' or a.dry
    if a.mode == 'pilot':
        spend, calls = a.max_spend or 0.50, a.max_calls or 400
    elif a.mode == 'full':
        spend, calls = a.max_spend or 6.00, a.max_calls or 20000
    else:
        spend, calls = 0.0, 10 ** 9
    budget = Budget(max_calls=calls, max_spend_usd=spend,
                    max_input_tokens=40_000_000, max_output_tokens=8_000_000)

    if not offline:
        llmmod.resolve_api_key()
        print('  api key fingerprint: %s' % llmmod.key_fingerprint())
    r = Runner(budget, offline=offline)
    print('  mode=%s  model=%s  budget: %s calls, $%.2f'
          % (a.mode, r.score_llm.model, format(calls, ','), spend))
    print('  request: %s' % json.dumps(r.score_llm.effective_request()))

    # (unit, score slice or None for all, score reps, rank reps)
    if a.mode == 'pilot':
        # Small score slices to measure repetition disagreement cheaply, but
        # FULL candidate lists for the rankings -- including the largest unit
        # in the scope, because the longest ordering is the one prompt that can
        # plausibly come back truncated or incomplete.
        plan = [(key, 12, 2, 1) for key in pilot_units(a.scope)]
    else:
        plan = [(key, None, a.reps, a.reps) for key in units(a.scope)]
    if not plan:
        print('  no exported units in scope %r; nothing to run.' % a.scope)
        return 0

    t0 = time.time()
    summary, produced = [], []
    for key, limit, reps, rank_reps in plan:
        feats = load(key)
        assert_descriptions_data_free(feats)
        slice_ = feats.head(limit) if limit else feats
        d = result_dir(key)
        SCOPE.assert_writable(a.scope, d)
        d.mkdir(parents=True, exist_ok=True)
        # offline and pilot results MUST NOT occupy the filenames a full
        # run writes, or the full run skips every unit as already done
        tag = {'pilot': 'pilot_', 'offline': 'offline_'}.get(a.mode, '')
        if a.dry:
            tag = 'dry_' + tag
        for rep in range(1, reps + 1):
            p = d / ('%sscore_rep%d.json' % (tag, rep))
            if p.exists():
                # still gated: a preserved result must pass the same checks
                produced.append({'method': 'score', 'path': str(p)})
                print('    skip (exists) %s rep%d score' % (key, rep)); continue
            rec = r.score_unit(key, slice_, rep, p)
            produced.append({'method': 'score', 'path': str(p)})
            print('    %-28s score rep%d: %d/%d scored, %d errors'
                  % (key, rep, rec['n_scored'], rec['n_candidates'],
                     len(rec['errors'])))
        for rep in range(1, rank_reps + 1):
            p = d / ('%srank_rep%d.json' % (tag, rep))
            if p.exists():
                produced.append({'method': 'rank', 'path': str(p)})
                print('    skip (exists) %s rep%d rank' % (key, rep)); continue
            rec = r.rank_unit(key, feats, rep, p)
            produced.append({'method': 'rank', 'path': str(p)})
            print('    %-28s rank  rep%d: complete=%s via %s%s'
                  % (key, rep, rec['complete'], rec['stage_used'],
                     '' if rec['complete'] else ' (%s)' % rec['error']))
        summary.append(key)

    dt = time.time() - t0
    print()
    print('  calls made    : %s' % format(r.calls, ','))
    print('  budget        : %s' % json.dumps(budget.snapshot()))
    print('  elapsed       : %.1f min  (%.2f s/call overall)'
          % (dt / 60, dt / max(1, r.calls)))
    _report_throughput(produced, a.scope)
    man = {'mode': a.mode, 'scope': a.scope, 'model': r.score_llm.model,
           'repetitions': a.reps, 'methods': ['score', 'rank'],
           'llm_seq': False, 'units': summary,
           'budget': budget.snapshot(), 'elapsed_s': round(dt, 1),
           'key_fingerprint': llmmod.key_fingerprint() if not offline else None,
           'request': r.score_llm.effective_request(),
           'finished_at': time.strftime('%Y-%m-%dT%H:%M:%S')}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / ('manifest_%s%s.json' % (a.mode, SCOPE.suffix(a.scope)))).write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')

    if a.mode == 'pilot':
        passed = pilot_gate(produced)
        man['gate_passed'] = bool(passed)
        (RESULTS / ('manifest_pilot%s.json'
                    % SCOPE.suffix(a.scope))).write_text(
            json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
        print()
        if not passed:
            print('  PILOT FAILED -- the full run is NOT started. Nothing '
                  'further is billed.')
            return 1
        print('  PILOT PASSED.')
        measured = (budget.input_tokens, budget.output_tokens, r.calls)
        if not a.then_full:
            print('  Re-run with --mode full to execute the study.')
            return 0
        # project the full bill from what the pilot actually measured
        per_call = (budget.spend_usd / r.calls) if r.calls else 0.0
        print('  --then-full given: starting the full study in this process.')
        ws, wr = planned_calls(a.scope)
        print('  pilot measured %.4f USD over %d calls (%.6f/call); the full '
              'study for scope %r is %s calls.'
              % (budget.spend_usd, r.calls, per_call, a.scope,
                 format(ws + wr, ',')))
        sys.argv = [sys.argv[0], '--mode', 'full', '--scope', a.scope]
        if a.dry:
            sys.argv += ['--dry']
        if a.max_spend is not None:
            sys.argv += ['--max-spend', str(a.max_spend)]
        return main()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
