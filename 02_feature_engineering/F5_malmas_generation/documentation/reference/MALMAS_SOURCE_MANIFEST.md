# MALMAS source reference manifest

The upstream repository was cloned **outside the project tree**, read only, and never executed.
Nothing from it is copied into this repository: this manifest is the evidence pointer, so every
file reference in `MALMAS_TECHNICAL_REVIEW.md` can be checked against the exact bytes that were read.

| field | value |
|---|---|
| remote | `https://github.com/MINE-USTC/MALMAS.git` |
| commit inspected | `241c40578e659a3cc9100ec733e750db45dfc2ed` |
| commit date | 2026-04-23 |
| inspected on | 2026-12-19 |
| clone location | session scratchpad, outside the project (not durable) |
| licence file at repository root | **none** |

## Files read in full, with their digests

| file | bytes | sha256 (first 16) |
|---|---:|---|
| `main_demo/pipeline.py` | 17073 | `bc32c4c7ae032a05` |
| `main_demo/main_func.py` | 30757 | `aa8cb973cf4c52cd` |
| `main_demo/memory.py` | 12221 | `51e0305d6a507886` |
| `main_demo/router.py` | 19634 | `2fe54255731e834b` |
| `main_demo/model_factory.py` | 14875 | `d0b01ad414d37396` |
| `main_demo/path_helper.py` | 635 | `8916b2f6bc2678fb` |
| `global_config.py` | 914 | `19a09a73460bbcf2` |
| `README.md` | 7054 | `769d682640e1d8d6` |
| `prompt_files/unaryfeature.txt` | 1469 | `bf66569ef4b2ae10` |
| `prompt_files/crosscompositional.txt` | 1438 | `82f544ccbf241590` |
| `prompt_files/aggregationconstruct.txt` | 1663 | `941615eed8360495` |
| `prompt_files/temporalfeature.txt` | 1592 | `1f9144fa217dbf18` |
| `prompt_files/localtransform.txt` | 1546 | `aacccdf980389b55` |
| `prompt_files/localpattern.txt` | 1558 | `d8e68a36f5c3842c` |
| `prompt_files/codegeneration.txt` | 1209 | `7d3eadfa8e471eb0` |
| `prompt_files/router.txt` | 1866 | `d365f1773cc1933c` |
| `data_file/Titanic/Titanic.py` | 6233 | `dce7e82ce785292b` |
| `data_file/Titanic/parsed_description.json` | 1153 | `1e65b472acb0acd5` |
| `data_file/Titanic/enriched_description.json` | 3804 | `d3ef7d842319c692` |
| `data_file/Titanic/taskdescription.txt` | 162 | `557469e8251596ab` |
| `baselines/LLMFE_demo/LICENSE` | 1094 | `806b49b26bca552f` |

## Repository inventory (not all read)

```
python modules      : 93
prompt templates    : 8
bundled datasets    : 21
example notebooks   : 21
licence files       : 1  (baselines/LLMFE_demo/LICENSE only)
git commits         : 13
```

## Documented but absent

`README.md` lists `main_demo/ablations.py` in its project structure and the bundled notebooks
import `MALMAS_random_experiments_without_memory_async` from it. **The file is not in the
repository.** The memory-ablation path described in the paper therefore cannot be reproduced from
this code as published.
