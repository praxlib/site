# Brief: what two kinds of user need from a catalogue

You are writing requirements from the user's side. You will be given two user profiles. For each one, say what that user comes to do and what the catalogue must do for them. Say what is needed, not how to provide it.

## The catalogue

It is a public, free map of which methods are used in which fields, for which problems, under one shared list of methods.

- A method is a named, repeatable way of doing something: a calculation, a laboratory procedure, a way of analysing interviews, a pattern of proof.
- It records what each field calls a method, where the method is used, and how methods relate to one another.
- Every statement in it carries its source.
- It links out to explanations. It does not write explanations itself.
- People add to it and correct it.

## Rules the owner has set

1. A contributor is either an ordinary person using an AI tool, or someone who works in the field.
2. Reviewing works like social media: people vote a line up or down, or report it.
3. A line is rewritten if it is disliked or reported enough.
4. A person in the field ranks above AI. AI work is still valid and is shown as AI work, so that nobody needs to pose as an expert.

Nothing else about the catalogue is decided for this task. Do not assume any particular screens, data layout, software or mechanism.

## The profiles

The file `profiles.md` in the same folder holds all ten user profiles. You cover the two named in your instructions. The other eight are there so you can see who else uses the catalogue and note where your users' needs clash with theirs. Do not write needs for the other eight.

## What to write for each of your two profiles

**Goals.** Four to six things this user comes to do. Each is one short sentence that starts with a verb. For each, give what sets it off (`trigger`) and how the user knows they are finished (`done_when`).

**Needs.** At most 20 per profile, each tied to one goal. A need is one of three kinds:

- `question`: something the catalogue must be able to tell this user. Write it in the user's own voice, as a question.
- `action`: something the catalogue must let this user do. Write it as "I can ...".
- `constraint`: a condition that must hold for this user, such as time, cost, device, identity or what they can be asked to know.

For every need give:

- `priority`: `must` (the user leaves without it), `should` (they notice its absence) or `could` (a bonus).
- `class`: `answer` (the catalogue must do this), `refuse` (the user wants it, but it falls outside what the catalogue is; the catalogue should say so plainly) or `rule` (the description above does not settle it, and the owner must decide).
- `why`: one sentence on why this user needs it, or why it is refused or needs a ruling.
- `test`: one sentence a tester could mark pass or fail. Start it "Given" or "When".
- `topic`: exactly one of: `finding`, `names`, `problems`, `uses`, `links between methods`, `evidence and sources`, `trust and checking`, `gaps`, `news and dates`, `contributing`, `voting and reporting`, `identity and standing`, `data and reuse`, `rules and running it`, `abuse`, `cost and effort`, `other`.

**Conflicts.** Where a need of this user clashes with another profile's interests, with one of the owner's rules, or with another of this user's own needs. Name what it clashes with.

**Assumptions.** Anything you had to assume about this user that the profile does not say.

For the profile "Someone gaming it", if it is one of yours: write the goals as what that user tries to do. Write each need as what the catalogue must make hard, costly or visible, from the point of view of everyone else, and say which attempt it answers.

## How to work

- Stay inside the profile. Write what this user would need, even where it is awkward for the catalogue.
- Be specific. "I can trust it" is not a need. "Who or what wrote this line, and when?" is.
- Do not design anything. No screens, buttons, file formats, scoring formulas or database tables.
- Do not pad. If a profile has twelve real needs, write twelve.
- Plain words and short sentences. Explain any term a general reader would not know.
- Work only from this brief and `profiles.md`. Do not read any other file in the workspace, and do not search the web.

## What to hand back

Write one JSON file at the path given in your instructions, in exactly this shape:

```json
{
  "agent": "A",
  "profiles": [
    {
      "profile": 1,
      "name": "The problem holder",
      "goals": [
        {"id": "P1-G1", "goal": "...", "trigger": "...", "done_when": "..."}
      ],
      "needs": [
        {"id": "P1-N01", "goal": "P1-G1", "kind": "question", "text": "...", "topic": "finding",
         "priority": "must", "class": "answer", "why": "...", "test": "Given ..."}
      ],
      "conflicts": [
        {"with": "profile 6", "text": "..."}
      ],
      "assumptions": ["..."]
    }
  ]
}
```

Use the profile number in every id: `P1-G1`, `P1-N01` for profile 1, `P10-G1`, `P10-N01` for profile 10. Check that the file parses as JSON before you finish.

Then reply with no more than 150 words: how many goals and needs you wrote for each profile, the two or three needs you think matter most, and the path of the file.
