# Revised user prompt and answer format (draft)

## User prompt template

````text
## Player-season to assess
- Positional group: {group}
- Main role: {role}[; also judge as: {second role}]
- Share of appearances by role: {role} {share}%, ...
- Age: {age}
- Competition: {competition}, season {season}
- Competitive tier: {tier} of 8
- Minutes: {minutes}; matches: {matches}; minutes per match: {x}
- Percentile reference: {n} regular {group} player-seasons, tier {tier}

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| {metric} | {raw value} | {1-99, ~1-99, few or n/a} | {same} |
...
### Secondary
...
### Context
...
````

Goalkeepers have one `percentile` column.

## JSON schema

The API writes required fields in this order, so the score comes after all the evidence.

````json
{
  "type": "object",
  "properties": {
    "role_assessment": {
      "type": "string",
      "description": "the player's main role and any other relevant role, 1 sentence"
    },
    "competitive_environment": {
      "type": "string",
      "description": "strength of the competition and what is usual there, 1 sentence"
    },
    "key_indicators": {
      "type": "array",
      "description": "the 4-6 most relevant metrics for this role",
      "items": {
        "type": "object",
        "properties": {
          "metric": {
            "type": "string",
            "description": "metric name exactly as in the profile"
          },
          "percentile": {
            "type": [
              "integer",
              "null"
            ],
            "description": "percentile from the profile, null if not given"
          },
          "assessment": {
            "type": "string",
            "enum": [
              "very weak",
              "weak",
              "usual",
              "strong",
              "very strong"
            ]
          }
        },
        "required": [
          "metric",
          "percentile",
          "assessment"
        ],
        "additionalProperties": false
      }
    },
    "strengths": {
      "type": "string",
      "description": "evidence for a higher level, 1-2 sentences"
    },
    "weaknesses": {
      "type": "string",
      "description": "evidence for a lower level that matters for this role, 1-2 sentences"
    },
    "data_reliability": {
      "type": "string",
      "description": "playing time, few attempts, missing values, 1 sentence"
    },
    "reference_comparison": {
      "type": "string",
      "description": "two or three reference players, by code, that are closest in performance and environment, and whether this player is above, level with or below each and why, 1-3 sentences"
    },
    "level_range": {
      "type": "string",
      "enum": [
        "0-29",
        "30-44",
        "45-59",
        "60-74",
        "75-89",
        "90-100"
      ]
    },
    "overall_score": {
      "type": "integer",
      "description": "professional level 0-100, inside level_range"
    },
    "confidence": {
      "type": "string",
      "enum": [
        "low",
        "medium",
        "high"
      ]
    }
  },
  "additionalProperties": false,
  "required": [
    "role_assessment",
    "competitive_environment",
    "key_indicators",
    "strengths",
    "weaknesses",
    "data_reliability",
    "reference_comparison",
    "level_range",
    "overall_score",
    "confidence"
  ]
}
````

## Illustration of an answer

**Written by hand to show the format. It is not a model answer**, so range, score and confidence are left open.

````json
{
  "role_assessment": "Centre-forward for the whole season.",
  "competitive_environment": "Premier League, tier 1: among the strongest competitions, where a usual regular already represents a high level.",
  "key_indicators": [
    {
      "metric": "Non-penalty goals per 90",
      "percentile": 95,
      "assessment": "very strong"
    },
    {
      "metric": "xG per 90",
      "percentile": 99,
      "assessment": "very strong"
    },
    {
      "metric": "Shots per 90",
      "percentile": 88,
      "assessment": "strong"
    },
    {
      "metric": "Touches in box per 90",
      "percentile": 92,
      "assessment": "very strong"
    },
    {
      "metric": "Goal conversion, %",
      "percentile": 92,
      "assessment": "very strong"
    }
  ],
  "strengths": "Scoring output and chance volume are near the top of the comparison group, supported by box presence and finishing.",
  "weaknesses": "Passing security, dribbling and duel success are low; they matter less for this role but limit his contribution outside the box.",
  "data_reliability": "Regular player with 2,033 minutes; some crossing and through-pass percentages rest on few attempts.",
  "reference_comparison": "<closest reference players by code, and whether he is above or below them>",
  "level_range": "<range>",
  "overall_score": "<whole number in that range>",
  "confidence": "<low, medium or high>"
}
````

## Automatic checks on every answer

- the score lies inside the chosen range
- every key metric exists in the profile
- every quoted percentile matches the profile

An answer whose score is outside its range is invalid and is sent once more, like an unreadable answer. Wrong metrics or percentiles are counted and reported.

The fields ask for football evidence, not for the model's private reasoning: Anthropic's guide warns that Haiku 5.5 may refuse requests to write out its reasoning. Refusals will be counted in the validation.