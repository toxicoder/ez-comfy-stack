---
title: "audio/albums/nill-bye/thirty-four-counts"
description: "Album graphs under audio/albums/nill-bye/thirty-four-counts (tracks, cover, album pack)."
tags: [workflows, generated, comfyui, audio, album]
---

# audio/albums/nill-bye/thirty-four-counts

**What's on this page**

- **Every track, cover, and album-pack graph** in this folder
- **Shared ACE-Step topology** (one printer, unique widgets per take)
- **Node parameter reference** for the types on these graphs

**What this enables**

- **Queuing one numbered take** or `album-render`
- **Reading tags, lyrics, seed, BPM** without opening raw JSON

**Who this is for:** studio users after `download-music`. Occupancy **audio** (cover stills are **klein** - separate session).

> Generated from `workflows/_lab/audio/albums/nill-bye/thirty-four-counts/`. Do not hand-edit this file.

## Purpose

Numbered takes under `audio/albums/nill-bye/thirty-four-counts/`. Queue one track, or `bazelisk run //:manage -- album-render --album nill-bye/thirty-four-counts`.

```text
## 01-thirty-four-counts

US-safe rap **71 s diss** take: **thirty four counts**. Fictional MC **Nill Bye** (science guy) roasting public-record satire of **Donald Trump**. Trump is a satire target, not a vocal identity. Native ACE-Step 1.5 turbo AIO. Queue this graph **on its own** - draft-first is the generic lane, not a prerequisite. Occupancy **audio** only; a longer Queue is expected.

1. Weights: `bazelisk run //:manage -- download-music --tier turbo` (same AIO dest as `download-podcast --tier acestep`; ~10 GB, opt-in, not `download-models`).
2. Prompt enhance is **off** so tags, BPM, language, and `[verse]`/`[chorus]` stay as written. Turn Enhance on only if you want the 4B rewriter.
3. Tags vs lyrics: tags are genre/instrument/vocal hints; lyrics are the bars. Section tags `[verse]` / `[chorus]` / `[spoken word]` are vocal hints operators may add.
4. Original lyrics only. No 'in the style of <living artist>'. No living-MC names. No famous-hook paraphrases.
5. ACE-Step vocal is an **invented** identity, not a cloned MC.
6. Sampler: 8 steps, cfg 1, euler, simple. Duration 71 s, bpm 88, language en, timesignature 4, key C minor, form v_bookend, generate_audio_codes true. Seed 367.
7. Saves: `01 - Thirty Four Counts` FLAC master + 320 kbps MP3 under `${COMFY_OUTPUT_DIR}`.
8. Cover separately: Queue **audio/albums/nill-bye/thirty-four-counts/cover.json** (its SaveImage writes the `albums/.../cover` prefix that `album-render --art generate` reads). Do not embed Klein here.
9. Human rewrite the lyrics before any release. Prompts are not authorship (USCO Part 2 / Thaler).
10. Do not co-resident with LTX / Wan / Klein on this Spark.

Beat-only pass: append instrumental, no vocals, and replace lyrics with [inst].

Occupancy: audio - stop Klein / Wan / LTX session. One GB10 job.
```

## Shared graph

```mermaid
flowchart LR
  N1["ACE-Step 1.5 turbo AIO"]
  N2["AuraFlow sampling"]
  N3["Song Duration"]
  N4["Latent length (seconds)"]
  N15["Rap lyrics"]
  N5["Rap prompt"]
  N6["ACE tags + lyrics"]
  N7["Negative (zero)"]
  N8["ACE sampler"]
  N9["ACE decode"]
  N10["FLAC master"]
  N11["MP3 320k"]
  N12["Operator note"]
  N13["Cover image"]
  N14["Album metadata"]
  N16["Detail"]
  N17["Check models"]
  N1 --> N2
  N1 --> N6
  N1 --> N9
  N2 --> N8
  N3 --> N4
  N3 --> N6
  N4 --> N8
  N15 --> N5
  N5 --> N6
  N6 --> N8
  N6 --> N7
  N7 --> N8
  N8 --> N9
  N9 --> N10
  N9 --> N11
  N9 --> N14
```

## Graphs in this album

| Graph | Nodes | Occupancy |
| --- | --- | --- |
| `audio/albums/nill-bye/thirty-four-counts/01-thirty-four-counts` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/02-one-eighty-seven` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/03-eleven-seven-eighty` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/04-fake-electors` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/05-bathroom-boxes` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/06-statement-of-worth` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/07-university-tab` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/08-ukraine-hold` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/09-travel-memo` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/10-zero-tolerance` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/11-census-question` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/12-paris-walkout` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/13-emoluments-suite` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/14-seven-fifty` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/15-carroll-tab` | 17 | audio |
| `audio/albums/nill-bye/thirty-four-counts/album` | 3 | none |
| `audio/albums/nill-bye/thirty-four-counts/cover` | 18 | klein |

## `01-thirty-four-counts`

Catalog id `audio/albums/nill-bye/thirty-four-counts/01-thirty-four-counts`.

US-safe rap diss: Nill Bye thirty-four-counts roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `71.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `71.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[chorus] Thirty four counts Nill Bye on the reimbursement Trump labeled a legal...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/01-thirty-four-counts` |

```text
[chorus]
Thirty four counts
Nill Bye on the reimbursement
Trump labeled a legal fee
A jury labeled thirty-four felonies
Discharge is not an acquittal
Your records failed the catch-and-kill

[verse]
May thirty, twenty-twenty-four
Manhattan found every count, felonies
One hundred thirty thousand hush, merchan
Wired so a story stayed buried
Trump repaid it as a retainer
The stubs said legal, the purpose didn't
Nill Bye opening the reimbursement
Cohen was the pass-through, not a firm
Pecker bagged the National Enquirer lane
Catch-and-kill as a campaign tool, enquirer
First former president with a felony sheet, pecker
The verdict sheet did not stutter

[verse]
Thirty-four identical false entries
A pattern, not a clerical oops
Trump needed the 2016 news quiet
So the books learned a second language
Nill Bye tracing the stub to the motive
Election influence dressed as payroll
Merchan kept the courtroom from a rally
You treated the bench like a bleacher
A gag order is not persecution
It is a ruler for a loud defendant
The jury sat through the whole method, stubs
Then they filled every box the same

[verse]
January ten, twenty-twenty-five
Unconditional discharge ten days out
Trump called it proof he won the case
Merchan called it the only sentence left
Nill Bye reading the discharge as a comma
The presidency ducked the penalty
It did not erase the thirty-four felonies
A comma is not a retraction
You ran on the silence you bought
Then you ran on the verdict as a trophy-claim, felonies
I score the entries, you score the rally
The ledger still has thirty-four ticks

[verse]
Science guy with a scarlet marker
A reimbursement is a data trail
Trump still selling innocence as a brand, merchan
The brand cannot un-check a box
Nill Bye posting the thirty four counts
Catch-and-kill is a method, not a vibe, enquirer
You hid a story from a ballot
Then you hid the payment from a ledger
Two hides, one motive, thirty-four boxes
A discharge is a courtesy of the office
Bring a reversal, not a rally chant
The counts already did the talking

[chorus]
Thirty four counts
Nill Bye on the reimbursement
Trump labeled a legal fee
A jury labeled thirty-four felonies
Discharge is not an acquittal
Your records failed the catch-and-kill

[outro]
stubs close
felonies stay
cut
yeah
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `boom bap, hip-hop, dusty drums, vinyl crackle, sampled piano stab, male rap voc...` |
| 2 | `[chorus] Thirty four counts Nill Bye on the reimbursement Trump labeled a legal...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/01-thirty-four-counts` |

```text
boom bap, hip-hop, dusty drums, vinyl crackle, sampled piano stab, male rap vocals, dry booth, no autotune, 88 bpm
```

```text
[chorus]
Thirty four counts
Nill Bye on the reimbursement
Trump labeled a legal fee
A jury labeled thirty-four felonies
Discharge is not an acquittal
Your records failed the catch-and-kill

[verse]
May thirty, twenty-twenty-four
Manhattan found every count, felonies
One hundred thirty thousand hush, merchan
Wired so a story stayed buried
Trump repaid it as a retainer
The stubs said legal, the purpose didn't
Nill Bye opening the reimbursement
Cohen was the pass-through, not a firm
Pecker bagged the National Enquirer lane
Catch-and-kill as a campaign tool, enquirer
First former president with a felony sheet, pecker
The verdict sheet did not stutter

[verse]
Thirty-four identical false entries
A pattern, not a clerical oops
Trump needed the 2016 news quiet
So the books learned a second language
Nill Bye tracing the stub to the motive
Election influence dressed as payroll
Merchan kept the courtroom from a rally
You treated the bench like a bleacher
A gag order is not persecution
It is a ruler for a loud defendant
The jury sat through the whole method, stubs
Then they filled every box the same

[verse]
January ten, twenty-twenty-five
Unconditional discharge ten days out
Trump called it proof he won the case
Merchan called it the only sentence left
Nill Bye reading the discharge as a comma
The presidency ducked the penalty
It did not erase the thirty-four felonies
A comma is not a retraction
You ran on the silence you bought
Then you ran on the verdict as a trophy-claim, felonies
I score the entries, you score the rally
The ledger still has thirty-four ticks

[verse]
Science guy with a scarlet marker
A reimbursement is a data trail
Trump still selling innocence as a brand, merchan
The brand cannot un-check a box
Nill Bye posting the thirty four counts
Catch-and-kill is a method, not a vibe, enquirer
You hid a story from a ballot
Then you hid the payment from a ledger
Two hides, one motive, thirty-four boxes
A discharge is a courtesy of the office
Bring a reversal, not a rally chant
The counts already did the talking

[chorus]
Thirty four counts
Nill Bye on the reimbursement
Trump labeled a legal fee
A jury labeled thirty-four felonies
Discharge is not an acquittal
Your records failed the catch-and-kill

[outro]
stubs close
felonies stay
cut
yeah
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `boom bap, hip-hop, dusty drums, vinyl crackle, sampled piano stab, male rap voc...` |
| 1 | `[chorus] Thirty four counts Nill Bye on the reimbursement Trump labeled a legal...` |
| 2 | `367` |
| 3 | `fixed` |
| 4 | `88` |
| 5 | `71.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `C minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
boom bap, hip-hop, dusty drums, vinyl crackle, sampled piano stab, male rap vocals, dry booth, no autotune, 88 bpm
```

```text
[chorus]
Thirty four counts
Nill Bye on the reimbursement
Trump labeled a legal fee
A jury labeled thirty-four felonies
Discharge is not an acquittal
Your records failed the catch-and-kill

[verse]
May thirty, twenty-twenty-four
Manhattan found every count, felonies
One hundred thirty thousand hush, merchan
Wired so a story stayed buried
Trump repaid it as a retainer
The stubs said legal, the purpose didn't
Nill Bye opening the reimbursement
Cohen was the pass-through, not a firm
Pecker bagged the National Enquirer lane
Catch-and-kill as a campaign tool, enquirer
First former president with a felony sheet, pecker
The verdict sheet did not stutter

[verse]
Thirty-four identical false entries
A pattern, not a clerical oops
Trump needed the 2016 news quiet
So the books learned a second language
Nill Bye tracing the stub to the motive
Election influence dressed as payroll
Merchan kept the courtroom from a rally
You treated the bench like a bleacher
A gag order is not persecution
It is a ruler for a loud defendant
The jury sat through the whole method, stubs
Then they filled every box the same

[verse]
January ten, twenty-twenty-five
Unconditional discharge ten days out
Trump called it proof he won the case
Merchan called it the only sentence left
Nill Bye reading the discharge as a comma
The presidency ducked the penalty
It did not erase the thirty-four felonies
A comma is not a retraction
You ran on the silence you bought
Then you ran on the verdict as a trophy-claim, felonies
I score the entries, you score the rally
The ledger still has thirty-four ticks

[verse]
Science guy with a scarlet marker
A reimbursement is a data trail
Trump still selling innocence as a brand, merchan
The brand cannot un-check a box
Nill Bye posting the thirty four counts
Catch-and-kill is a method, not a vibe, enquirer
You hid a story from a ballot
Then you hid the payment from a ledger
Two hides, one motive, thirty-four boxes
A discharge is a courtesy of the office
Bring a reversal, not a rally chant
The counts already did the talking

[chorus]
Thirty four counts
Nill Bye on the reimbursement
Trump labeled a legal fee
A jury labeled thirty-four felonies
Discharge is not an acquittal
Your records failed the catch-and-kill

[outro]
stubs close
felonies stay
cut
yeah
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `367` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `01 - Thirty Four Counts` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `01 - Thirty Four Counts` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Thirty Four Counts` |
| 3 | `1` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `01 - Thirty Four Counts` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `02-one-eighty-seven`

Catalog id `audio/albums/nill-bye/thirty-four-counts/02-one-eighty-seven`.

US-safe rap diss: Nill Bye one-eighty-seven roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `120.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `120.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[spoken word] One ten p.m. Ellipse Four seventeen the video One hundred eighty-...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/02-one-eighty-seven` |

```text
[spoken word]
One ten p.m. Ellipse
Four seventeen the video
One hundred eighty-seven minutes
Dining room, Fox on
Dereliction

[intro]
stopwatch click
Nill Bye stopwatching the Ellipse

[verse]
One ten, the Ellipse speech closed, ellipse
March to the Capitol was the last cue
Trump wanted a motorcade into the riot
Secret Service boxed the tantrum in the car
Nill Bye timing the idle minutes
One twenty-five, a dining-room head-of-table, cipollone
Fox as the only brief in the room, stopwatch
Photographer told to bag the camera
Cipollone said say it now, leave
You could not be moved, the committee said
Officers took the beating in the meantime
The switch stayed off on purpose

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[verse]
Pence was the named target in the chant
You had the one voice the mob would hear
Trump sat through the smash and the crush
Aides, family, allies texting Meadows
Nill Bye mad at a spectator presidency
The only person who could call it off
Waited until four seventeen for a clip, dereliction
Then mixed go-home with you are special
A script said peaceful. You skipped the word
You kept the steal in the same breath
That is not confusion, that is a choice
The stopwatch already filed it

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[breakdown - hats only]

[verse]
One hundred eighty-seven is a measurement
Not a mood, not a vibe, a duration
Trump later called it a loving afternoon
The officers called it a war zone
Nill Bye keeping the committee clock, ellipse
Cheney named it supreme dereliction
Thompson said something is wrong with that wait
A dining room is not a command post
Cable is not an intelligence brief
Special is not an order to disperse
You praised the people who broke the glass
Then you ran on their mugshots as saints

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[verse]
Twenty-twenty-five you called them hostages
The minutes did not get shorter with the brand, cipollone
Trump still selling a tourist afternoon
The tape is the officers, not the merch
Nill Bye posting the one eighty seven
A stopwatch does not take a side
I want a switch flipped at one eleven
You wanted a show from a dining chair, stopwatch
Keep the boom-bap, print the duration
One ten to four seventeen is the whole thesis
Very special is a tell, not a pardon of physics
The Capitol already knew the idle minutes

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[inst - pocket snare, hats only]

[outro]
stopwatch rest
minutes stand
cut
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `boom bap, hip-hop, dry snare, upright bass, male rap vocals, dry booth, no auto...` |
| 2 | `[spoken word] One ten p.m. Ellipse Four seventeen the video One hundred eighty-...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/02-one-eighty-seven` |

```text
boom bap, hip-hop, dry snare, upright bass, male rap vocals, dry booth, no autotune, 86 bpm
```

```text
[spoken word]
One ten p.m. Ellipse
Four seventeen the video
One hundred eighty-seven minutes
Dining room, Fox on
Dereliction

[intro]
stopwatch click
Nill Bye stopwatching the Ellipse

[verse]
One ten, the Ellipse speech closed, ellipse
March to the Capitol was the last cue
Trump wanted a motorcade into the riot
Secret Service boxed the tantrum in the car
Nill Bye timing the idle minutes
One twenty-five, a dining-room head-of-table, cipollone
Fox as the only brief in the room, stopwatch
Photographer told to bag the camera
Cipollone said say it now, leave
You could not be moved, the committee said
Officers took the beating in the meantime
The switch stayed off on purpose

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[verse]
Pence was the named target in the chant
You had the one voice the mob would hear
Trump sat through the smash and the crush
Aides, family, allies texting Meadows
Nill Bye mad at a spectator presidency
The only person who could call it off
Waited until four seventeen for a clip, dereliction
Then mixed go-home with you are special
A script said peaceful. You skipped the word
You kept the steal in the same breath
That is not confusion, that is a choice
The stopwatch already filed it

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[breakdown - hats only]

[verse]
One hundred eighty-seven is a measurement
Not a mood, not a vibe, a duration
Trump later called it a loving afternoon
The officers called it a war zone
Nill Bye keeping the committee clock, ellipse
Cheney named it supreme dereliction
Thompson said something is wrong with that wait
A dining room is not a command post
Cable is not an intelligence brief
Special is not an order to disperse
You praised the people who broke the glass
Then you ran on their mugshots as saints

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[verse]
Twenty-twenty-five you called them hostages
The minutes did not get shorter with the brand, cipollone
Trump still selling a tourist afternoon
The tape is the officers, not the merch
Nill Bye posting the one eighty seven
A stopwatch does not take a side
I want a switch flipped at one eleven
You wanted a show from a dining chair, stopwatch
Keep the boom-bap, print the duration
One ten to four seventeen is the whole thesis
Very special is a tell, not a pardon of physics
The Capitol already knew the idle minutes

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[inst - pocket snare, hats only]

[outro]
stopwatch rest
minutes stand
cut
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `boom bap, hip-hop, dry snare, upright bass, male rap vocals, dry booth, no auto...` |
| 1 | `[spoken word] One ten p.m. Ellipse Four seventeen the video One hundred eighty-...` |
| 2 | `373` |
| 3 | `fixed` |
| 4 | `86` |
| 5 | `120.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `F# minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
boom bap, hip-hop, dry snare, upright bass, male rap vocals, dry booth, no autotune, 86 bpm
```

```text
[spoken word]
One ten p.m. Ellipse
Four seventeen the video
One hundred eighty-seven minutes
Dining room, Fox on
Dereliction

[intro]
stopwatch click
Nill Bye stopwatching the Ellipse

[verse]
One ten, the Ellipse speech closed, ellipse
March to the Capitol was the last cue
Trump wanted a motorcade into the riot
Secret Service boxed the tantrum in the car
Nill Bye timing the idle minutes
One twenty-five, a dining-room head-of-table, cipollone
Fox as the only brief in the room, stopwatch
Photographer told to bag the camera
Cipollone said say it now, leave
You could not be moved, the committee said
Officers took the beating in the meantime
The switch stayed off on purpose

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[verse]
Pence was the named target in the chant
You had the one voice the mob would hear
Trump sat through the smash and the crush
Aides, family, allies texting Meadows
Nill Bye mad at a spectator presidency
The only person who could call it off
Waited until four seventeen for a clip, dereliction
Then mixed go-home with you are special
A script said peaceful. You skipped the word
You kept the steal in the same breath
That is not confusion, that is a choice
The stopwatch already filed it

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[breakdown - hats only]

[verse]
One hundred eighty-seven is a measurement
Not a mood, not a vibe, a duration
Trump later called it a loving afternoon
The officers called it a war zone
Nill Bye keeping the committee clock, ellipse
Cheney named it supreme dereliction
Thompson said something is wrong with that wait
A dining room is not a command post
Cable is not an intelligence brief
Special is not an order to disperse
You praised the people who broke the glass
Then you ran on their mugshots as saints

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[verse]
Twenty-twenty-five you called them hostages
The minutes did not get shorter with the brand, cipollone
Trump still selling a tourist afternoon
The tape is the officers, not the merch
Nill Bye posting the one eighty seven
A stopwatch does not take a side
I want a switch flipped at one eleven
You wanted a show from a dining chair, stopwatch
Keep the boom-bap, print the duration
One ten to four seventeen is the whole thesis
Very special is a tell, not a pardon of physics
The Capitol already knew the idle minutes

[chorus]
One eighty seven
Nill Bye on the idle minutes
Trump watched the breach on cable
Then praised the crowd as very special
A president is a switch, not a spectator
Your dining room failed the Capitol

[inst - pocket snare, hats only]

[outro]
stopwatch rest
minutes stand
cut
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `373` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `02 - One Eighty Seven` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `02 - One Eighty Seven` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `One Eighty Seven` |
| 3 | `2` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `02 - One Eighty Seven` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `03-eleven-seven-eighty`

Catalog id `audio/albums/nill-bye/thirty-four-counts/03-eleven-seven-eighty`.

US-safe rap diss: Nill Bye eleven-seven-eighty roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `176.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `176.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[intro] tape hiss Nill Bye transcribing [verse] January two, a Saturday pressur...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/03-eleven-seven-eighty` |

```text
[intro]
tape hiss
Nill Bye transcribing

[verse]
January two, a Saturday pressure-call, raffensperger
Brad Raffensperger, fellow Republican
Trump wanted eleven thousand seven hundred eighty
One more than the eleven thousand seven hundred seventy-nine
Nill Bye transcribing the Georgia tape
The state had counted, audited, recounted
Biden's margin did not move for a threat
You offered a criminal overlay if they refused
Dead voters at five thousand, they found two
The data you have is wrong, he said
You said recalculate. He said stand by the numbers
A secretary of state is not a vending slot, canvass

[verse]
Jazz hop brushes on a recorded hour
Muted trumpet under a demand dressed as math, remainder
Trump treated a certified result as a suggestion
Find is a verb with a destination built in
Nill Bye mad at a hunt for uncast ballots
You do not find votes the way you find a sock
You count them, then you live with the total
Meadows asked for compromise on a certified sheet, raffensperger
Compromise is for a bill, not a tally
Georgia already ran the machine and the hand
Three methods, one winner, zero magic remainder
The tape is the exhibit, not a gossip mill

[pre-chorus]
Eleven seven eighty
Nill Bye on the Georgia tape

[chorus]
Eleven seven eighty
Nill Bye on the Georgia tape
Trump asked to find a margin-plus-one
Raffensperger kept the certified math
Three counts, same winner, one ask
Your find was a demand, not an audit

[verse]
Fulton theories, suitcase lore, scanned-thrice myths
Each one died in the same conversation
Trump kept stacking debunked clips as if volume were proof
Raffensperger kept answering with the actual canvass
Nill Bye filing the margin-plus-one ask
One more than you lost by is not a coincidence
It is the tell that the number was the goal
Accuracy was the costume, canvass
A Republican official still said no
That no is the whole civic method, remainder
You wanted a colleague to break his own count, raffensperger
He declined, and the tape kept running

[verse]
Years on, you still tour the same remainder
As if a recording were a rumor you could out-shout
Trump still sure Georgia hid a sock-drawer of ballots
The drawer was a certified canvass
Nill Bye posting the eleven seven eighty
A find-request is a pressure campaign
I want a tally, you want a remainder that fits
Keep the brushes, print the ask
Eleven thousand seven hundred eighty is not an audit finding
It is a shopping list, canvass
The tape already priced the errand, remainder
Raffensperger already closed the register

[outro]
tape stop
margin holds
cut
yeah
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `jazz hop, brushed drums, upright bass, muted trumpet, male rap vocals, dry boot...` |
| 2 | `[intro] tape hiss Nill Bye transcribing [verse] January two, a Saturday pressur...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/03-eleven-seven-eighty` |

```text
jazz hop, brushed drums, upright bass, muted trumpet, male rap vocals, dry booth, no autotune, 90 bpm
```

```text
[intro]
tape hiss
Nill Bye transcribing

[verse]
January two, a Saturday pressure-call, raffensperger
Brad Raffensperger, fellow Republican
Trump wanted eleven thousand seven hundred eighty
One more than the eleven thousand seven hundred seventy-nine
Nill Bye transcribing the Georgia tape
The state had counted, audited, recounted
Biden's margin did not move for a threat
You offered a criminal overlay if they refused
Dead voters at five thousand, they found two
The data you have is wrong, he said
You said recalculate. He said stand by the numbers
A secretary of state is not a vending slot, canvass

[verse]
Jazz hop brushes on a recorded hour
Muted trumpet under a demand dressed as math, remainder
Trump treated a certified result as a suggestion
Find is a verb with a destination built in
Nill Bye mad at a hunt for uncast ballots
You do not find votes the way you find a sock
You count them, then you live with the total
Meadows asked for compromise on a certified sheet, raffensperger
Compromise is for a bill, not a tally
Georgia already ran the machine and the hand
Three methods, one winner, zero magic remainder
The tape is the exhibit, not a gossip mill

[pre-chorus]
Eleven seven eighty
Nill Bye on the Georgia tape

[chorus]
Eleven seven eighty
Nill Bye on the Georgia tape
Trump asked to find a margin-plus-one
Raffensperger kept the certified math
Three counts, same winner, one ask
Your find was a demand, not an audit

[verse]
Fulton theories, suitcase lore, scanned-thrice myths
Each one died in the same conversation
Trump kept stacking debunked clips as if volume were proof
Raffensperger kept answering with the actual canvass
Nill Bye filing the margin-plus-one ask
One more than you lost by is not a coincidence
It is the tell that the number was the goal
Accuracy was the costume, canvass
A Republican official still said no
That no is the whole civic method, remainder
You wanted a colleague to break his own count, raffensperger
He declined, and the tape kept running

[verse]
Years on, you still tour the same remainder
As if a recording were a rumor you could out-shout
Trump still sure Georgia hid a sock-drawer of ballots
The drawer was a certified canvass
Nill Bye posting the eleven seven eighty
A find-request is a pressure campaign
I want a tally, you want a remainder that fits
Keep the brushes, print the ask
Eleven thousand seven hundred eighty is not an audit finding
It is a shopping list, canvass
The tape already priced the errand, remainder
Raffensperger already closed the register

[outro]
tape stop
margin holds
cut
yeah
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `jazz hop, brushed drums, upright bass, muted trumpet, male rap vocals, dry boot...` |
| 1 | `[intro] tape hiss Nill Bye transcribing [verse] January two, a Saturday pressur...` |
| 2 | `379` |
| 3 | `fixed` |
| 4 | `90` |
| 5 | `176.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `A minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
jazz hop, brushed drums, upright bass, muted trumpet, male rap vocals, dry booth, no autotune, 90 bpm
```

```text
[intro]
tape hiss
Nill Bye transcribing

[verse]
January two, a Saturday pressure-call, raffensperger
Brad Raffensperger, fellow Republican
Trump wanted eleven thousand seven hundred eighty
One more than the eleven thousand seven hundred seventy-nine
Nill Bye transcribing the Georgia tape
The state had counted, audited, recounted
Biden's margin did not move for a threat
You offered a criminal overlay if they refused
Dead voters at five thousand, they found two
The data you have is wrong, he said
You said recalculate. He said stand by the numbers
A secretary of state is not a vending slot, canvass

[verse]
Jazz hop brushes on a recorded hour
Muted trumpet under a demand dressed as math, remainder
Trump treated a certified result as a suggestion
Find is a verb with a destination built in
Nill Bye mad at a hunt for uncast ballots
You do not find votes the way you find a sock
You count them, then you live with the total
Meadows asked for compromise on a certified sheet, raffensperger
Compromise is for a bill, not a tally
Georgia already ran the machine and the hand
Three methods, one winner, zero magic remainder
The tape is the exhibit, not a gossip mill

[pre-chorus]
Eleven seven eighty
Nill Bye on the Georgia tape

[chorus]
Eleven seven eighty
Nill Bye on the Georgia tape
Trump asked to find a margin-plus-one
Raffensperger kept the certified math
Three counts, same winner, one ask
Your find was a demand, not an audit

[verse]
Fulton theories, suitcase lore, scanned-thrice myths
Each one died in the same conversation
Trump kept stacking debunked clips as if volume were proof
Raffensperger kept answering with the actual canvass
Nill Bye filing the margin-plus-one ask
One more than you lost by is not a coincidence
It is the tell that the number was the goal
Accuracy was the costume, canvass
A Republican official still said no
That no is the whole civic method, remainder
You wanted a colleague to break his own count, raffensperger
He declined, and the tape kept running

[verse]
Years on, you still tour the same remainder
As if a recording were a rumor you could out-shout
Trump still sure Georgia hid a sock-drawer of ballots
The drawer was a certified canvass
Nill Bye posting the eleven seven eighty
A find-request is a pressure campaign
I want a tally, you want a remainder that fits
Keep the brushes, print the ask
Eleven thousand seven hundred eighty is not an audit finding
It is a shopping list, canvass
The tape already priced the errand, remainder
Raffensperger already closed the register

[outro]
tape stop
margin holds
cut
yeah
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `379` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `03 - Eleven Seven Eighty` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `03 - Eleven Seven Eighty` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Eleven Seven Eighty` |
| 3 | `3` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `03 - Eleven Seven Eighty` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `04-fake-electors`

Catalog id `audio/albums/nill-bye/thirty-four-counts/04-fake-electors`.

US-safe rap diss: Nill Bye fake-electors roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `80.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `80.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[verse] Arizona, Georgia, Michigan, Nevada New Mexico, Pennsylvania, Wisconsin ...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/04-fake-electors` |

```text
[verse]
Arizona, Georgia, Michigan, Nevada
New Mexico, Pennsylvania, Wisconsin
Trump lost the certified electors in all seven
So a parallel slate signed a fiction
Nill Bye reading the seven slates
Chesebro sketched the expansion after the first memo, ascertainment
Giuliani ran the phone tree like a field office
Wilenchik wrote fake in quotes and sent it anyway
Pence was supposed to treat the fiction as a fork
The Electoral Count Act does not sell forks
Judge Carter called the illegality obvious
Obvious is a holding, not an insult

[chorus]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[verse]
Industrial percussion on a forged college
Distorted bass under a costume ballot
Trump was briefed that the Pence card was a violation
He still walked Eastman into the room, chesebro
Nill Bye mad at a second college as a prop
Dec fourteen the real electors met at noon
Your extras met in a different hallway
Same date, opposite authority
A certificate of ascertainment is a governor's act, wilenchik
You tried to photocopy the seal with a Sharpie energy
Ronna was asked to staff the extras
A party chair is not a printer for electors

[chorus]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[inst - pocket snare, hats only]

[verse]
April twenty-twenty-six, California closed the file, ascertainment
Eastman disbarred for the false statements and the scheme
Trump still touring the memo as a theory
A disbarment is a profession voting no
Nill Bye filing the architect's sanction
Patently false in court papers is not a vibe, chesebro
It is a finding with a five-thousand sanction beside it
Seven states is a conspiracy of paperwork
Not a grassroots mix-up
You needed Pence to launder the extras on January six
He would not, so the extras died as exhibits
The exhibits did not die as evidence

[chorus - half-time drums]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[verse]
A college is a count, not a costume shop
You opened a second shop and called it law, wilenchik
Trump still sure a memo can mint a win
A memo cannot mint a slate the governor did not sign
Nill Bye posting the fake electors
I want a certificate, you want a photocopy
Keep the metal, print the seven names
Eastman paid a license, you kept the theory
The Pence card was never in the deck
It was a sticky note on a statute you disliked
Bring a governor's seal or sit down, ascertainment
The extras already told on the errand, chesebro

[chorus - half-time drums]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[outro]
slates fold
college stands
cut
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `industrial hip-hop, metal percussion, distorted bass, male rap vocals, dry boot...` |
| 2 | `[verse] Arizona, Georgia, Michigan, Nevada New Mexico, Pennsylvania, Wisconsin ...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/04-fake-electors` |

```text
industrial hip-hop, metal percussion, distorted bass, male rap vocals, dry booth, no autotune, 108 bpm
```

```text
[verse]
Arizona, Georgia, Michigan, Nevada
New Mexico, Pennsylvania, Wisconsin
Trump lost the certified electors in all seven
So a parallel slate signed a fiction
Nill Bye reading the seven slates
Chesebro sketched the expansion after the first memo, ascertainment
Giuliani ran the phone tree like a field office
Wilenchik wrote fake in quotes and sent it anyway
Pence was supposed to treat the fiction as a fork
The Electoral Count Act does not sell forks
Judge Carter called the illegality obvious
Obvious is a holding, not an insult

[chorus]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[verse]
Industrial percussion on a forged college
Distorted bass under a costume ballot
Trump was briefed that the Pence card was a violation
He still walked Eastman into the room, chesebro
Nill Bye mad at a second college as a prop
Dec fourteen the real electors met at noon
Your extras met in a different hallway
Same date, opposite authority
A certificate of ascertainment is a governor's act, wilenchik
You tried to photocopy the seal with a Sharpie energy
Ronna was asked to staff the extras
A party chair is not a printer for electors

[chorus]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[inst - pocket snare, hats only]

[verse]
April twenty-twenty-six, California closed the file, ascertainment
Eastman disbarred for the false statements and the scheme
Trump still touring the memo as a theory
A disbarment is a profession voting no
Nill Bye filing the architect's sanction
Patently false in court papers is not a vibe, chesebro
It is a finding with a five-thousand sanction beside it
Seven states is a conspiracy of paperwork
Not a grassroots mix-up
You needed Pence to launder the extras on January six
He would not, so the extras died as exhibits
The exhibits did not die as evidence

[chorus - half-time drums]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[verse]
A college is a count, not a costume shop
You opened a second shop and called it law, wilenchik
Trump still sure a memo can mint a win
A memo cannot mint a slate the governor did not sign
Nill Bye posting the fake electors
I want a certificate, you want a photocopy
Keep the metal, print the seven names
Eastman paid a license, you kept the theory
The Pence card was never in the deck
It was a sticky note on a statute you disliked
Bring a governor's seal or sit down, ascertainment
The extras already told on the errand, chesebro

[chorus - half-time drums]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[outro]
slates fold
college stands
cut
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `industrial hip-hop, metal percussion, distorted bass, male rap vocals, dry boot...` |
| 1 | `[verse] Arizona, Georgia, Michigan, Nevada New Mexico, Pennsylvania, Wisconsin ...` |
| 2 | `383` |
| 3 | `fixed` |
| 4 | `108` |
| 5 | `80.0` |
| 6 | `2` |
| 7 | `en` |
| 8 | `D minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
industrial hip-hop, metal percussion, distorted bass, male rap vocals, dry booth, no autotune, 108 bpm
```

```text
[verse]
Arizona, Georgia, Michigan, Nevada
New Mexico, Pennsylvania, Wisconsin
Trump lost the certified electors in all seven
So a parallel slate signed a fiction
Nill Bye reading the seven slates
Chesebro sketched the expansion after the first memo, ascertainment
Giuliani ran the phone tree like a field office
Wilenchik wrote fake in quotes and sent it anyway
Pence was supposed to treat the fiction as a fork
The Electoral Count Act does not sell forks
Judge Carter called the illegality obvious
Obvious is a holding, not an insult

[chorus]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[verse]
Industrial percussion on a forged college
Distorted bass under a costume ballot
Trump was briefed that the Pence card was a violation
He still walked Eastman into the room, chesebro
Nill Bye mad at a second college as a prop
Dec fourteen the real electors met at noon
Your extras met in a different hallway
Same date, opposite authority
A certificate of ascertainment is a governor's act, wilenchik
You tried to photocopy the seal with a Sharpie energy
Ronna was asked to staff the extras
A party chair is not a printer for electors

[chorus]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[inst - pocket snare, hats only]

[verse]
April twenty-twenty-six, California closed the file, ascertainment
Eastman disbarred for the false statements and the scheme
Trump still touring the memo as a theory
A disbarment is a profession voting no
Nill Bye filing the architect's sanction
Patently false in court papers is not a vibe, chesebro
It is a finding with a five-thousand sanction beside it
Seven states is a conspiracy of paperwork
Not a grassroots mix-up
You needed Pence to launder the extras on January six
He would not, so the extras died as exhibits
The exhibits did not die as evidence

[chorus - half-time drums]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[verse]
A college is a count, not a costume shop
You opened a second shop and called it law, wilenchik
Trump still sure a memo can mint a win
A memo cannot mint a slate the governor did not sign
Nill Bye posting the fake electors
I want a certificate, you want a photocopy
Keep the metal, print the seven names
Eastman paid a license, you kept the theory
The Pence card was never in the deck
It was a sticky note on a statute you disliked
Bring a governor's seal or sit down, ascertainment
The extras already told on the errand, chesebro

[chorus - half-time drums]
Fake electors
Nill Bye on the seven slates
Trump needed a paper Biden did not win
So a memo tried to mint a second college
Eastman wrote the obvious illegal
Your ascertainment was a costume ballot

[outro]
slates fold
college stands
cut
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `383` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `04 - Fake Electors` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `04 - Fake Electors` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Fake Electors` |
| 3 | `4` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `04 - Fake Electors` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `05-bathroom-boxes`

Catalog id `audio/albums/nill-bye/thirty-four-counts/05-bathroom-boxes`.

US-safe rap diss: Nill Bye bathroom-boxes roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `131.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `131.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[intro] brass sting Nill Bye inventorying [verse] Boxes in a bath, boxes on a s...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/05-bathroom-boxes` |

```text
[intro]
brass sting
Nill Bye inventorying

[verse]
Boxes in a bath, boxes on a stage, maralago
A chandelier over a classified pile
Trump treated a club as a file room, sf312
NARA asked, the club slow-walked
Nill Bye inventorying the Mar-a-Lago stacks
A SCIF has a door, a lock, a method, chandelier
A toilet has none of those on purpose
The FBI found what the subpoena already named
Empty folders with classified banners still on them
A banner is not a souvenir
It is a handling instruction you ignored
The photo did the cataloging for you

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[verse]
Brass band snare on a closet inventory
Tuba under a chandelier that never signed an SF-312
Trump said I declassified with my mind
A mind is not a marking, a log, or a courier
Nill Bye mad at telepathy as a records act, maralago
The Espionage Act cares about possession and storage
Not about a feeling you had on a fairway
Later dockets moved, later charges shifted
The boxes did not become a spa display
A dropped case is not a clean closet
The inventory still sits in the photograph
You cannot un-stack a picture

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[inst - pocket snare, hats only]

[verse]
Mar-a-Lago is a club that sells memberships
Members walk halls. Staff walk halls. Cameras walk halls
Trump stored the country's paper in a traffic pattern
That is the opposite of need-to-know
Nill Bye filing the bathroom as a storage site
A ballroom is for dancing, not for compartments
You mixed the two and called it a library
Libraries have catalogs. You had piles
The subpoena named documents. The bath produced boxes
A mismatch that large is a method, sf312
Not a packing error on moving day
Moving day does not last two years

[verse]
Keep the tuba, print the chandelier shot, chandelier
A classified banner in a bathroom is the whole joke
Trump still selling mind-powers as a records policy, maralago
The policy is a lock, a log, a courier, a SCIF
Nill Bye posting the bathroom boxes
I want a compartment, you want a closet
I want a marking, you want a vibe, sf312
The photo already picked a side
Storage is the offense the picture proves
Later lawyering cannot redecorate the tile

[bridge]
Bring a SCIF, lose the toilet
The stacks already told on the club

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[outro]
tuba mute
boxes stay
cut
yeah
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `brass band, tuba bass, snare cadence, male rap vocals, dry booth, no autotune, ...` |
| 2 | `[intro] brass sting Nill Bye inventorying [verse] Boxes in a bath, boxes on a s...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/05-bathroom-boxes` |

```text
brass band, tuba bass, snare cadence, male rap vocals, dry booth, no autotune, 112 bpm
```

```text
[intro]
brass sting
Nill Bye inventorying

[verse]
Boxes in a bath, boxes on a stage, maralago
A chandelier over a classified pile
Trump treated a club as a file room, sf312
NARA asked, the club slow-walked
Nill Bye inventorying the Mar-a-Lago stacks
A SCIF has a door, a lock, a method, chandelier
A toilet has none of those on purpose
The FBI found what the subpoena already named
Empty folders with classified banners still on them
A banner is not a souvenir
It is a handling instruction you ignored
The photo did the cataloging for you

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[verse]
Brass band snare on a closet inventory
Tuba under a chandelier that never signed an SF-312
Trump said I declassified with my mind
A mind is not a marking, a log, or a courier
Nill Bye mad at telepathy as a records act, maralago
The Espionage Act cares about possession and storage
Not about a feeling you had on a fairway
Later dockets moved, later charges shifted
The boxes did not become a spa display
A dropped case is not a clean closet
The inventory still sits in the photograph
You cannot un-stack a picture

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[inst - pocket snare, hats only]

[verse]
Mar-a-Lago is a club that sells memberships
Members walk halls. Staff walk halls. Cameras walk halls
Trump stored the country's paper in a traffic pattern
That is the opposite of need-to-know
Nill Bye filing the bathroom as a storage site
A ballroom is for dancing, not for compartments
You mixed the two and called it a library
Libraries have catalogs. You had piles
The subpoena named documents. The bath produced boxes
A mismatch that large is a method, sf312
Not a packing error on moving day
Moving day does not last two years

[verse]
Keep the tuba, print the chandelier shot, chandelier
A classified banner in a bathroom is the whole joke
Trump still selling mind-powers as a records policy, maralago
The policy is a lock, a log, a courier, a SCIF
Nill Bye posting the bathroom boxes
I want a compartment, you want a closet
I want a marking, you want a vibe, sf312
The photo already picked a side
Storage is the offense the picture proves
Later lawyering cannot redecorate the tile

[bridge]
Bring a SCIF, lose the toilet
The stacks already told on the club

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[outro]
tuba mute
boxes stay
cut
yeah
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `brass band, tuba bass, snare cadence, male rap vocals, dry booth, no autotune, ...` |
| 1 | `[intro] brass sting Nill Bye inventorying [verse] Boxes in a bath, boxes on a s...` |
| 2 | `389` |
| 3 | `fixed` |
| 4 | `112` |
| 5 | `131.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `E minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
brass band, tuba bass, snare cadence, male rap vocals, dry booth, no autotune, 112 bpm
```

```text
[intro]
brass sting
Nill Bye inventorying

[verse]
Boxes in a bath, boxes on a stage, maralago
A chandelier over a classified pile
Trump treated a club as a file room, sf312
NARA asked, the club slow-walked
Nill Bye inventorying the Mar-a-Lago stacks
A SCIF has a door, a lock, a method, chandelier
A toilet has none of those on purpose
The FBI found what the subpoena already named
Empty folders with classified banners still on them
A banner is not a souvenir
It is a handling instruction you ignored
The photo did the cataloging for you

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[verse]
Brass band snare on a closet inventory
Tuba under a chandelier that never signed an SF-312
Trump said I declassified with my mind
A mind is not a marking, a log, or a courier
Nill Bye mad at telepathy as a records act, maralago
The Espionage Act cares about possession and storage
Not about a feeling you had on a fairway
Later dockets moved, later charges shifted
The boxes did not become a spa display
A dropped case is not a clean closet
The inventory still sits in the photograph
You cannot un-stack a picture

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[inst - pocket snare, hats only]

[verse]
Mar-a-Lago is a club that sells memberships
Members walk halls. Staff walk halls. Cameras walk halls
Trump stored the country's paper in a traffic pattern
That is the opposite of need-to-know
Nill Bye filing the bathroom as a storage site
A ballroom is for dancing, not for compartments
You mixed the two and called it a library
Libraries have catalogs. You had piles
The subpoena named documents. The bath produced boxes
A mismatch that large is a method, sf312
Not a packing error on moving day
Moving day does not last two years

[verse]
Keep the tuba, print the chandelier shot, chandelier
A classified banner in a bathroom is the whole joke
Trump still selling mind-powers as a records policy, maralago
The policy is a lock, a log, a courier, a SCIF
Nill Bye posting the bathroom boxes
I want a compartment, you want a closet
I want a marking, you want a vibe, sf312
The photo already picked a side
Storage is the offense the picture proves
Later lawyering cannot redecorate the tile

[bridge]
Bring a SCIF, lose the toilet
The stacks already told on the club

[chorus]
Bathroom boxes
Nill Bye on the Mar-a-Lago stacks
Trump stored classifieds by a toilet
A ballroom closet is not a SCIF
The photo is the inventory
Your storage failed the classification

[outro]
tuba mute
boxes stay
cut
yeah
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `389` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `05 - Bathroom Boxes` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `05 - Bathroom Boxes` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Bathroom Boxes` |
| 3 | `5` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `05 - Bathroom Boxes` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `06-statement-of-worth`

Catalog id `audio/albums/nill-bye/thirty-four-counts/06-statement-of-worth`.

US-safe rap diss: Nill Bye statement-of-worth roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `187.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `187.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[verse] A statement of financial condition is a tool, engoron Banks and insurer...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/06-statement-of-worth` |

```text
[verse]
A statement of financial condition is a tool, engoron
Banks and insurers price the person from the tool, triplex
Trump's tool grew penthouses, clubs, and air
Triplex square-footage that a tape would not love
Nill Bye appraising the inflated SFSs
Engoron sat through the three-month bench trial, disgorgement
The ill-gotten savings had a dollar figure
Three hundred fifty-four million and change at first blush
Interest made it uglier while the appeal slept
Then August twenty-twenty-five, a panel called the fine excessive
Eighth Amendment on the disgorgement, split on the merits
Excessive is a size complaint, not a blessing of the books

[verse]
Folk guitar on a phantom floor, engoron
Room mic on a square-foot that never existed
Trump blamed accountants, then praised the same books
A defendant cannot be the author and the bystander
Nill Bye mad at a costume net-worth
Mar-a-Lago as a palace on paper, a club in fact, triplex
Golf courses priced like they had never met weather, disgorgement
The Old Post Office lease rode the same costume, engoron
You do not get cheaper money for a fiction
And then keep the fiction when the tape comes out
A gag order followed the courtroom mouth
The books were the exhibit, the mouth was the encore

[verse]
James brought the case as a consumer protection
You brought a rally as a defense exhibit
Trump still touring the tossed penalty as innocence
A vacated dollar is not a vacated appraisal
Nill Bye filing the difference with a scarlet marker
The panel said the fine was too big
It did not say the penthouse grew an extra floor in reality
Size of remedy and truth of statement are different axes
You collapsed them because the collapse is useful
Useful is not the same as accurate
I want the square-footage, you want the headline, triplex
The tape already walked the triplex

[verse]
Keep the fiddle, print the phantom floor, disgorgement
A statement of worth is a representation
Trump still sure a tossed fine un-inflates a club
Un-inflate is a verb the building cannot do
Nill Bye posting the statement of worth
Bring a tape measure, lose the costume, engoron
Banks priced the costume. That was the harm
A later size-check on the remedy is not a blessing
The finding was the inflation
The fight was the dollar
You won a size argument and sold it as a baptism
The penthouse still has the floors it has

[pre-chorus]
Statement of worth
Nill Bye on the inflated SFSs

[chorus]
Statement of worth
Nill Bye on the inflated SFSs
Trump sold a number banks could price
Engoron found the number was a costume
A tossed fine is not a tossed finding
Your penthouse gained a phantom floor

[outro]
folk strings rest
appraisal holds
cut
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `folk, acoustic guitar, shaker, room mic, male rap vocals, dry booth, no autotun...` |
| 2 | `[verse] A statement of financial condition is a tool, engoron Banks and insurer...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/06-statement-of-worth` |

```text
folk, acoustic guitar, shaker, room mic, male rap vocals, dry booth, no autotune, 82 bpm
```

```text
[verse]
A statement of financial condition is a tool, engoron
Banks and insurers price the person from the tool, triplex
Trump's tool grew penthouses, clubs, and air
Triplex square-footage that a tape would not love
Nill Bye appraising the inflated SFSs
Engoron sat through the three-month bench trial, disgorgement
The ill-gotten savings had a dollar figure
Three hundred fifty-four million and change at first blush
Interest made it uglier while the appeal slept
Then August twenty-twenty-five, a panel called the fine excessive
Eighth Amendment on the disgorgement, split on the merits
Excessive is a size complaint, not a blessing of the books

[verse]
Folk guitar on a phantom floor, engoron
Room mic on a square-foot that never existed
Trump blamed accountants, then praised the same books
A defendant cannot be the author and the bystander
Nill Bye mad at a costume net-worth
Mar-a-Lago as a palace on paper, a club in fact, triplex
Golf courses priced like they had never met weather, disgorgement
The Old Post Office lease rode the same costume, engoron
You do not get cheaper money for a fiction
And then keep the fiction when the tape comes out
A gag order followed the courtroom mouth
The books were the exhibit, the mouth was the encore

[verse]
James brought the case as a consumer protection
You brought a rally as a defense exhibit
Trump still touring the tossed penalty as innocence
A vacated dollar is not a vacated appraisal
Nill Bye filing the difference with a scarlet marker
The panel said the fine was too big
It did not say the penthouse grew an extra floor in reality
Size of remedy and truth of statement are different axes
You collapsed them because the collapse is useful
Useful is not the same as accurate
I want the square-footage, you want the headline, triplex
The tape already walked the triplex

[verse]
Keep the fiddle, print the phantom floor, disgorgement
A statement of worth is a representation
Trump still sure a tossed fine un-inflates a club
Un-inflate is a verb the building cannot do
Nill Bye posting the statement of worth
Bring a tape measure, lose the costume, engoron
Banks priced the costume. That was the harm
A later size-check on the remedy is not a blessing
The finding was the inflation
The fight was the dollar
You won a size argument and sold it as a baptism
The penthouse still has the floors it has

[pre-chorus]
Statement of worth
Nill Bye on the inflated SFSs

[chorus]
Statement of worth
Nill Bye on the inflated SFSs
Trump sold a number banks could price
Engoron found the number was a costume
A tossed fine is not a tossed finding
Your penthouse gained a phantom floor

[outro]
folk strings rest
appraisal holds
cut
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `folk, acoustic guitar, shaker, room mic, male rap vocals, dry booth, no autotun...` |
| 1 | `[verse] A statement of financial condition is a tool, engoron Banks and insurer...` |
| 2 | `397` |
| 3 | `fixed` |
| 4 | `82` |
| 5 | `187.0` |
| 6 | `3` |
| 7 | `en` |
| 8 | `G minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
folk, acoustic guitar, shaker, room mic, male rap vocals, dry booth, no autotune, 82 bpm
```

```text
[verse]
A statement of financial condition is a tool, engoron
Banks and insurers price the person from the tool, triplex
Trump's tool grew penthouses, clubs, and air
Triplex square-footage that a tape would not love
Nill Bye appraising the inflated SFSs
Engoron sat through the three-month bench trial, disgorgement
The ill-gotten savings had a dollar figure
Three hundred fifty-four million and change at first blush
Interest made it uglier while the appeal slept
Then August twenty-twenty-five, a panel called the fine excessive
Eighth Amendment on the disgorgement, split on the merits
Excessive is a size complaint, not a blessing of the books

[verse]
Folk guitar on a phantom floor, engoron
Room mic on a square-foot that never existed
Trump blamed accountants, then praised the same books
A defendant cannot be the author and the bystander
Nill Bye mad at a costume net-worth
Mar-a-Lago as a palace on paper, a club in fact, triplex
Golf courses priced like they had never met weather, disgorgement
The Old Post Office lease rode the same costume, engoron
You do not get cheaper money for a fiction
And then keep the fiction when the tape comes out
A gag order followed the courtroom mouth
The books were the exhibit, the mouth was the encore

[verse]
James brought the case as a consumer protection
You brought a rally as a defense exhibit
Trump still touring the tossed penalty as innocence
A vacated dollar is not a vacated appraisal
Nill Bye filing the difference with a scarlet marker
The panel said the fine was too big
It did not say the penthouse grew an extra floor in reality
Size of remedy and truth of statement are different axes
You collapsed them because the collapse is useful
Useful is not the same as accurate
I want the square-footage, you want the headline, triplex
The tape already walked the triplex

[verse]
Keep the fiddle, print the phantom floor, disgorgement
A statement of worth is a representation
Trump still sure a tossed fine un-inflates a club
Un-inflate is a verb the building cannot do
Nill Bye posting the statement of worth
Bring a tape measure, lose the costume, engoron
Banks priced the costume. That was the harm
A later size-check on the remedy is not a blessing
The finding was the inflation
The fight was the dollar
You won a size argument and sold it as a baptism
The penthouse still has the floors it has

[pre-chorus]
Statement of worth
Nill Bye on the inflated SFSs

[chorus]
Statement of worth
Nill Bye on the inflated SFSs
Trump sold a number banks could price
Engoron found the number was a costume
A tossed fine is not a tossed finding
Your penthouse gained a phantom floor

[outro]
folk strings rest
appraisal holds
cut
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `397` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `06 - Statement of Worth` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `06 - Statement of Worth` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Statement of Worth` |
| 3 | `6` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `06 - Statement of Worth` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `07-university-tab`

Catalog id `audio/albums/nill-bye/thirty-four-counts/07-university-tab`.

US-safe rap diss: Nill Bye university-tab roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `89.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `89.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[verse] Up to thirty-five thousand for a mentorship Three-day tickets in the fi...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/07-university-tab` |

```text
[verse]
Up to thirty-five thousand for a mentorship
Three-day tickets in the fifteen-hundred lane
Trump's name on the banner, not in the classroom
Depositions said he did not choose the instructors
Nill Bye totaling the twenty-five million
High-pressure upsells after the free taste
A university that was a seminar with a trademark
Schneiderman stacked the New York piece beside the class
Curiel had a jury date ten days from the deal
You settled so the oath would not share a week with a stand
A president-elect does not like a witness chair, curiel
The students liked a refund more than a cameo

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
Country train-beat on a sold last name
Fiddle under a faculty that never met the dean
Trump mocked businessmen who settle, then settled
The mock is the tell when the check follows
Nill Bye mad at a trademark dressed as a campus
Hand-picked was the ad. Unpicked was the deposition
Those two sentences cannot share a catalog
Restitution around half the fees for the class
A million in penalties to New York on the education law, schneiderman
You called it a university. The state called it a violation
Sell, sell, sell was the instructor's job description
A job description is a method, not a vibe, mentorship

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
March twenty-seventeen, final approval landed
The refunds moved. The trademark did not become a campus
Trump still selling the deal as a nuisance tax
Twenty-five million is a large nuisance if it is only noise
Nill Bye filing the university tab, curiel
A last name is not a syllabus
A syllabus is not a pressure room, schneiderman
You stacked all three and cashed the confusion
Students paid for Trump. They got a closer
That delta is the whole consumer case
Bring a faculty, lose the upsell
The settlement already priced the delta

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
Keep the steel, print the twenty-five million
A seminar can be honest. This one sold a ghost dean
Trump still sure a trademark teaches real estate
A trademark teaches recognition, not a deal
Nill Bye posting the seminar refund
I want a syllabus, you want a closer
I want a pick, you want a poster
The deposition already picked a side
Hand-picked died on the record, mentorship
The refund is the aftertaste

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[bridge]
Keep the fiddle, lose the campus costume, curiel
The students already sat the course

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[outro]
steel rest
refunds move
cut
yeah
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `country, steel guitar, fiddle, train beat, male rap vocals, dry booth, no autot...` |
| 2 | `[verse] Up to thirty-five thousand for a mentorship Three-day tickets in the fi...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/07-university-tab` |

```text
country, steel guitar, fiddle, train beat, male rap vocals, dry booth, no autotune, 100 bpm
```

```text
[verse]
Up to thirty-five thousand for a mentorship
Three-day tickets in the fifteen-hundred lane
Trump's name on the banner, not in the classroom
Depositions said he did not choose the instructors
Nill Bye totaling the twenty-five million
High-pressure upsells after the free taste
A university that was a seminar with a trademark
Schneiderman stacked the New York piece beside the class
Curiel had a jury date ten days from the deal
You settled so the oath would not share a week with a stand
A president-elect does not like a witness chair, curiel
The students liked a refund more than a cameo

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
Country train-beat on a sold last name
Fiddle under a faculty that never met the dean
Trump mocked businessmen who settle, then settled
The mock is the tell when the check follows
Nill Bye mad at a trademark dressed as a campus
Hand-picked was the ad. Unpicked was the deposition
Those two sentences cannot share a catalog
Restitution around half the fees for the class
A million in penalties to New York on the education law, schneiderman
You called it a university. The state called it a violation
Sell, sell, sell was the instructor's job description
A job description is a method, not a vibe, mentorship

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
March twenty-seventeen, final approval landed
The refunds moved. The trademark did not become a campus
Trump still selling the deal as a nuisance tax
Twenty-five million is a large nuisance if it is only noise
Nill Bye filing the university tab, curiel
A last name is not a syllabus
A syllabus is not a pressure room, schneiderman
You stacked all three and cashed the confusion
Students paid for Trump. They got a closer
That delta is the whole consumer case
Bring a faculty, lose the upsell
The settlement already priced the delta

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
Keep the steel, print the twenty-five million
A seminar can be honest. This one sold a ghost dean
Trump still sure a trademark teaches real estate
A trademark teaches recognition, not a deal
Nill Bye posting the seminar refund
I want a syllabus, you want a closer
I want a pick, you want a poster
The deposition already picked a side
Hand-picked died on the record, mentorship
The refund is the aftertaste

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[bridge]
Keep the fiddle, lose the campus costume, curiel
The students already sat the course

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[outro]
steel rest
refunds move
cut
yeah
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `country, steel guitar, fiddle, train beat, male rap vocals, dry booth, no autot...` |
| 1 | `[verse] Up to thirty-five thousand for a mentorship Three-day tickets in the fi...` |
| 2 | `401` |
| 3 | `fixed` |
| 4 | `100` |
| 5 | `89.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `B minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
country, steel guitar, fiddle, train beat, male rap vocals, dry booth, no autotune, 100 bpm
```

```text
[verse]
Up to thirty-five thousand for a mentorship
Three-day tickets in the fifteen-hundred lane
Trump's name on the banner, not in the classroom
Depositions said he did not choose the instructors
Nill Bye totaling the twenty-five million
High-pressure upsells after the free taste
A university that was a seminar with a trademark
Schneiderman stacked the New York piece beside the class
Curiel had a jury date ten days from the deal
You settled so the oath would not share a week with a stand
A president-elect does not like a witness chair, curiel
The students liked a refund more than a cameo

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
Country train-beat on a sold last name
Fiddle under a faculty that never met the dean
Trump mocked businessmen who settle, then settled
The mock is the tell when the check follows
Nill Bye mad at a trademark dressed as a campus
Hand-picked was the ad. Unpicked was the deposition
Those two sentences cannot share a catalog
Restitution around half the fees for the class
A million in penalties to New York on the education law, schneiderman
You called it a university. The state called it a violation
Sell, sell, sell was the instructor's job description
A job description is a method, not a vibe, mentorship

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
March twenty-seventeen, final approval landed
The refunds moved. The trademark did not become a campus
Trump still selling the deal as a nuisance tax
Twenty-five million is a large nuisance if it is only noise
Nill Bye filing the university tab, curiel
A last name is not a syllabus
A syllabus is not a pressure room, schneiderman
You stacked all three and cashed the confusion
Students paid for Trump. They got a closer
That delta is the whole consumer case
Bring a faculty, lose the upsell
The settlement already priced the delta

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[verse]
Keep the steel, print the twenty-five million
A seminar can be honest. This one sold a ghost dean
Trump still sure a trademark teaches real estate
A trademark teaches recognition, not a deal
Nill Bye posting the seminar refund
I want a syllabus, you want a closer
I want a pick, you want a poster
The deposition already picked a side
Hand-picked died on the record, mentorship
The refund is the aftertaste

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[bridge]
Keep the fiddle, lose the campus costume, curiel
The students already sat the course

[chorus]
University tab
Nill Bye on the twenty-five million
Trump sold a last name as a faculty
Instructors he did not pick taught the pitch
A settlement is a refund with a calendar
Your seminar failed the students

[outro]
steel rest
refunds move
cut
yeah
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `401` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `07 - University Tab` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `07 - University Tab` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `University Tab` |
| 3 | `7` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `07 - University Tab` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `08-ukraine-hold`

Catalog id `audio/albums/nill-bye/thirty-four-counts/08-ukraine-hold`.

US-safe rap diss: Nill Bye ukraine-hold roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `143.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `143.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[intro] blues harp bite Nill Bye tracing aid [verse] Three hundred ninety-one m...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/08-ukraine-hold` |

```text
[intro]
blues harp bite
Nill Bye tracing aid

[verse]
Three hundred ninety-one million in security assistance
Voted, appropriated, then paused in the pipeline
Trump wanted a public Ukraine statement on a rival
The pause sat on the money until the press got loud, sondland
Nill Bye tracing the frozen assistance
A president can review a flow. He cannot pawn it
Sondland told the committees the why was the ask
The ask was dirt, the pawn was Javelins and support
Ambassadors shuffled. A memo became a talking point, javelins
The perfect call was imperfect on arrival
A transcript is not a blessing
It is a record of the errand, assistance

[verse]
Blues shuffle on a paused appropriation
Guitar sting under a personal errand in a war budget
Trump treated a partner as a campaign research desk, sondland
Aid is not a retainer for a smear
Nill Bye mad at a freeze with a why
The House impeached. That is a constitutional instrument
The Senate acquitted. That is a vote, not a lab result
Acquittal is not a finding that the pause was a review
It is a finding that two-thirds would not remove
Those are different machines
You sold the second as if it un-paused the first, javelins
The money had already learned the errand, assistance

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[verse]
A rival's name in a security pipeline is the tell, sondland
Reviews do not need a presser from Kyiv
Trump still touring the perfect-call brand, javelins
Perfect is a marketing word for a messy transcript
Nill Bye filing the Ukraine hold
Quid pro quo is Latin for the why Sondland named
You can dislike the Latin. You cannot dislike the pause, assistance
The pause is in the OMB paper and the calendar
The articles are in the Congressional Record, sondland
I want an appropriation that arrives
You wanted a statement that campaigns
Those wants do not share a national-security file, javelins

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[verse]
Keep the harmonica, print the three-ninety-one
A freeze is a lever. You put a rival on the lever
Trump still sure an acquittal un-asks the ask
An acquittal un-removes a person, not an errand, assistance
Nill Bye posting the Ukraine hold
Bring a review memo that never names a rival
Lose the pawn-shop in a security pipeline
The House already wrote the instrument
The Senate already sat
The money already waited
Waiting was the policy, sondland
The errand was the why

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[outro]
harmonica rest
aid unpaused
cut
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `blues, guitar sting, shuffled snare, harmonica, male rap vocals, dry booth, no ...` |
| 2 | `[intro] blues harp bite Nill Bye tracing aid [verse] Three hundred ninety-one m...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/08-ukraine-hold` |

```text
blues, guitar sting, shuffled snare, harmonica, male rap vocals, dry booth, no autotune, 74 bpm
```

```text
[intro]
blues harp bite
Nill Bye tracing aid

[verse]
Three hundred ninety-one million in security assistance
Voted, appropriated, then paused in the pipeline
Trump wanted a public Ukraine statement on a rival
The pause sat on the money until the press got loud, sondland
Nill Bye tracing the frozen assistance
A president can review a flow. He cannot pawn it
Sondland told the committees the why was the ask
The ask was dirt, the pawn was Javelins and support
Ambassadors shuffled. A memo became a talking point, javelins
The perfect call was imperfect on arrival
A transcript is not a blessing
It is a record of the errand, assistance

[verse]
Blues shuffle on a paused appropriation
Guitar sting under a personal errand in a war budget
Trump treated a partner as a campaign research desk, sondland
Aid is not a retainer for a smear
Nill Bye mad at a freeze with a why
The House impeached. That is a constitutional instrument
The Senate acquitted. That is a vote, not a lab result
Acquittal is not a finding that the pause was a review
It is a finding that two-thirds would not remove
Those are different machines
You sold the second as if it un-paused the first, javelins
The money had already learned the errand, assistance

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[verse]
A rival's name in a security pipeline is the tell, sondland
Reviews do not need a presser from Kyiv
Trump still touring the perfect-call brand, javelins
Perfect is a marketing word for a messy transcript
Nill Bye filing the Ukraine hold
Quid pro quo is Latin for the why Sondland named
You can dislike the Latin. You cannot dislike the pause, assistance
The pause is in the OMB paper and the calendar
The articles are in the Congressional Record, sondland
I want an appropriation that arrives
You wanted a statement that campaigns
Those wants do not share a national-security file, javelins

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[verse]
Keep the harmonica, print the three-ninety-one
A freeze is a lever. You put a rival on the lever
Trump still sure an acquittal un-asks the ask
An acquittal un-removes a person, not an errand, assistance
Nill Bye posting the Ukraine hold
Bring a review memo that never names a rival
Lose the pawn-shop in a security pipeline
The House already wrote the instrument
The Senate already sat
The money already waited
Waiting was the policy, sondland
The errand was the why

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[outro]
harmonica rest
aid unpaused
cut
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `blues, guitar sting, shuffled snare, harmonica, male rap vocals, dry booth, no ...` |
| 1 | `[intro] blues harp bite Nill Bye tracing aid [verse] Three hundred ninety-one m...` |
| 2 | `409` |
| 3 | `fixed` |
| 4 | `74` |
| 5 | `143.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `F minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
blues, guitar sting, shuffled snare, harmonica, male rap vocals, dry booth, no autotune, 74 bpm
```

```text
[intro]
blues harp bite
Nill Bye tracing aid

[verse]
Three hundred ninety-one million in security assistance
Voted, appropriated, then paused in the pipeline
Trump wanted a public Ukraine statement on a rival
The pause sat on the money until the press got loud, sondland
Nill Bye tracing the frozen assistance
A president can review a flow. He cannot pawn it
Sondland told the committees the why was the ask
The ask was dirt, the pawn was Javelins and support
Ambassadors shuffled. A memo became a talking point, javelins
The perfect call was imperfect on arrival
A transcript is not a blessing
It is a record of the errand, assistance

[verse]
Blues shuffle on a paused appropriation
Guitar sting under a personal errand in a war budget
Trump treated a partner as a campaign research desk, sondland
Aid is not a retainer for a smear
Nill Bye mad at a freeze with a why
The House impeached. That is a constitutional instrument
The Senate acquitted. That is a vote, not a lab result
Acquittal is not a finding that the pause was a review
It is a finding that two-thirds would not remove
Those are different machines
You sold the second as if it un-paused the first, javelins
The money had already learned the errand, assistance

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[verse]
A rival's name in a security pipeline is the tell, sondland
Reviews do not need a presser from Kyiv
Trump still touring the perfect-call brand, javelins
Perfect is a marketing word for a messy transcript
Nill Bye filing the Ukraine hold
Quid pro quo is Latin for the why Sondland named
You can dislike the Latin. You cannot dislike the pause, assistance
The pause is in the OMB paper and the calendar
The articles are in the Congressional Record, sondland
I want an appropriation that arrives
You wanted a statement that campaigns
Those wants do not share a national-security file, javelins

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[verse]
Keep the harmonica, print the three-ninety-one
A freeze is a lever. You put a rival on the lever
Trump still sure an acquittal un-asks the ask
An acquittal un-removes a person, not an errand, assistance
Nill Bye posting the Ukraine hold
Bring a review memo that never names a rival
Lose the pawn-shop in a security pipeline
The House already wrote the instrument
The Senate already sat
The money already waited
Waiting was the policy, sondland
The errand was the why

[chorus]
Ukraine hold
Nill Bye on the frozen assistance
Trump wanted a personal errand for a pause
Sondland said the hold had a why
The House wrote articles. The Senate sat on them
Your freeze was a quid, not a review

[outro]
harmonica rest
aid unpaused
cut
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `409` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `08 - Ukraine Hold` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `08 - Ukraine Hold` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Ukraine Hold` |
| 3 | `8` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `08 - Ukraine Hold` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `09-travel-memo`

Catalog id `audio/albums/nill-bye/thirty-four-counts/09-travel-memo`.

US-safe rap diss: Nill Bye travel-memo roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `198.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `198.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[intro] lo-fi rhodes Nill Bye reading the roster [verse] January twenty-seven, ...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/09-travel-memo` |

```text
[intro]
lo-fi rhodes
Nill Bye reading the roster

[verse]
January twenty-seven, twenty-seventeen
Executive Order 13769, a seven-country roster
Trump froze entry on a Friday and stunned the airports
Green-card holders in the same blunt net at first, entryfreeze
Nill Bye reading the entry freeze
A security method names a person, a visa, a fact, rosterseven
A roster names a map and calls the map a threat
Airports became the implementation desk, terminals
Lawyers slept on floors. That is a design tell, entryfreeze
You can screen. You cannot outsource screening to a continent-color
The blunt tool was the point of the presser, rosterseven
Precision would not have made the same noise

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
Lo-fi drums on a revised roster
Vinyl crackle under a headline that needed a court
Trump had to walk the first order into a second, then a third
Revision is an admission dressed as a sequel
Nill Bye mad at a list sold as a method, terminals
Hawaii went up. Other benches went up
The Supreme Court later blessed a narrower later version
A later version is not a baptism of the first weekend
The first weekend is the implementation you chose
Chaos at a terminal is a policy output
Not an accident of paperwork
You wanted the noise. The noise arrived

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
A faith is not a security file, entryfreeze
I will not borrow your smear to roast the smear
Trump campaigned on a total shutdown of a faith
Then the counsel shop turned it into a country roster
Nill Bye filing the translation as the tell, rosterseven
If the method were vetting, the memo would vet
The memo listed. Listing is easier than vetting
Easier is not safer
Safer is casework, interviews, data, appeals
You picked a roster because a roster photographs
A photograph is not a screen
The terminals already knew the difference

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
Keep the rhodes, print the seven names
A blunt tool can be revised. The bluntness was the design
Trump still selling the first weekend as strength
Strength would have been a method that survived the first bench
Nill Bye posting the travel memo, terminals
I want a screen, you want a roster
I want a person, you want a map, entryfreeze
The airports already graded the implementation
Revision is the aftertaste of a blunt tool, rosterseven
Bring casework, lose the continent-color
The list already told on the headline, terminals
A headline is not a security method, entryfreeze

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[outro]
rhodes fade
roster stays
cut
yeah
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `lo-fi hip-hop, dusty drums, rhodes, vinyl crackle, male rap vocals, dry booth, ...` |
| 2 | `[intro] lo-fi rhodes Nill Bye reading the roster [verse] January twenty-seven, ...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/09-travel-memo` |

```text
lo-fi hip-hop, dusty drums, rhodes, vinyl crackle, male rap vocals, dry booth, no autotune, 86 bpm
```

```text
[intro]
lo-fi rhodes
Nill Bye reading the roster

[verse]
January twenty-seven, twenty-seventeen
Executive Order 13769, a seven-country roster
Trump froze entry on a Friday and stunned the airports
Green-card holders in the same blunt net at first, entryfreeze
Nill Bye reading the entry freeze
A security method names a person, a visa, a fact, rosterseven
A roster names a map and calls the map a threat
Airports became the implementation desk, terminals
Lawyers slept on floors. That is a design tell, entryfreeze
You can screen. You cannot outsource screening to a continent-color
The blunt tool was the point of the presser, rosterseven
Precision would not have made the same noise

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
Lo-fi drums on a revised roster
Vinyl crackle under a headline that needed a court
Trump had to walk the first order into a second, then a third
Revision is an admission dressed as a sequel
Nill Bye mad at a list sold as a method, terminals
Hawaii went up. Other benches went up
The Supreme Court later blessed a narrower later version
A later version is not a baptism of the first weekend
The first weekend is the implementation you chose
Chaos at a terminal is a policy output
Not an accident of paperwork
You wanted the noise. The noise arrived

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
A faith is not a security file, entryfreeze
I will not borrow your smear to roast the smear
Trump campaigned on a total shutdown of a faith
Then the counsel shop turned it into a country roster
Nill Bye filing the translation as the tell, rosterseven
If the method were vetting, the memo would vet
The memo listed. Listing is easier than vetting
Easier is not safer
Safer is casework, interviews, data, appeals
You picked a roster because a roster photographs
A photograph is not a screen
The terminals already knew the difference

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
Keep the rhodes, print the seven names
A blunt tool can be revised. The bluntness was the design
Trump still selling the first weekend as strength
Strength would have been a method that survived the first bench
Nill Bye posting the travel memo, terminals
I want a screen, you want a roster
I want a person, you want a map, entryfreeze
The airports already graded the implementation
Revision is the aftertaste of a blunt tool, rosterseven
Bring casework, lose the continent-color
The list already told on the headline, terminals
A headline is not a security method, entryfreeze

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[outro]
rhodes fade
roster stays
cut
yeah
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `lo-fi hip-hop, dusty drums, rhodes, vinyl crackle, male rap vocals, dry booth, ...` |
| 1 | `[intro] lo-fi rhodes Nill Bye reading the roster [verse] January twenty-seven, ...` |
| 2 | `419` |
| 3 | `fixed` |
| 4 | `86` |
| 5 | `198.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `C minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
lo-fi hip-hop, dusty drums, rhodes, vinyl crackle, male rap vocals, dry booth, no autotune, 86 bpm
```

```text
[intro]
lo-fi rhodes
Nill Bye reading the roster

[verse]
January twenty-seven, twenty-seventeen
Executive Order 13769, a seven-country roster
Trump froze entry on a Friday and stunned the airports
Green-card holders in the same blunt net at first, entryfreeze
Nill Bye reading the entry freeze
A security method names a person, a visa, a fact, rosterseven
A roster names a map and calls the map a threat
Airports became the implementation desk, terminals
Lawyers slept on floors. That is a design tell, entryfreeze
You can screen. You cannot outsource screening to a continent-color
The blunt tool was the point of the presser, rosterseven
Precision would not have made the same noise

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
Lo-fi drums on a revised roster
Vinyl crackle under a headline that needed a court
Trump had to walk the first order into a second, then a third
Revision is an admission dressed as a sequel
Nill Bye mad at a list sold as a method, terminals
Hawaii went up. Other benches went up
The Supreme Court later blessed a narrower later version
A later version is not a baptism of the first weekend
The first weekend is the implementation you chose
Chaos at a terminal is a policy output
Not an accident of paperwork
You wanted the noise. The noise arrived

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
A faith is not a security file, entryfreeze
I will not borrow your smear to roast the smear
Trump campaigned on a total shutdown of a faith
Then the counsel shop turned it into a country roster
Nill Bye filing the translation as the tell, rosterseven
If the method were vetting, the memo would vet
The memo listed. Listing is easier than vetting
Easier is not safer
Safer is casework, interviews, data, appeals
You picked a roster because a roster photographs
A photograph is not a screen
The terminals already knew the difference

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[verse]
Keep the rhodes, print the seven names
A blunt tool can be revised. The bluntness was the design
Trump still selling the first weekend as strength
Strength would have been a method that survived the first bench
Nill Bye posting the travel memo, terminals
I want a screen, you want a roster
I want a person, you want a map, entryfreeze
The airports already graded the implementation
Revision is the aftertaste of a blunt tool, rosterseven
Bring casework, lose the continent-color
The list already told on the headline, terminals
A headline is not a security method, entryfreeze

[chorus]
Travel memo
Nill Bye on the seven-country list
Trump signed a blunt entry freeze
A list is not a security method
Courts made you revise the blunt tool
Your ban was a headline with a roster

[outro]
rhodes fade
roster stays
cut
yeah
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `419` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `09 - Travel Memo` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `09 - Travel Memo` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Travel Memo` |
| 3 | `9` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `09 - Travel Memo` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `10-zero-tolerance`

Catalog id `audio/albums/nill-bye/thirty-four-counts/10-zero-tolerance`.

US-safe rap diss: Nill Bye zero-tolerance roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `100.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `100.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[intro] soft snare Nill Bye reading memos [verse] Spring twenty-eighteen, a pro...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/10-zero-tolerance` |

```text
[intro]
soft snare
Nill Bye reading memos

[verse]
Spring twenty-eighteen, a prosecutorial switch
Misdemeanor crossing charged as a rule, not a triage
Trump's cabinet put children on a different bus
Because the adult went to a dock
Nill Bye reading the separation memo, oigcount
DHS OIG later counted the chaos in the handoff
Thousands of children, tracking that lagged the policy, reunification
A government that cannot find the child it moved
Has confessed the design was the shock, not the file, handoff
Deterrence that uses a child is not border craft
It is a lever pulled on a person who cannot vote the lever
That is the punch-up: the lever, not the child

[verse]
Neo-soul keys on a prosecutorial parenting step
Warm bass under a file that lost its own matches
Trump said the law made him do it
The law did not require the child on a separate bus
Nill Bye mad at a choice sold as a statute, oigcount
Sessions announced the zero. Nielsen inherited the mess
A later order tried to look like mercy
Mercy after the shock is a presser, not a method, reunification
Reunification became a scavenger hunt with lawyers
A scavenger hunt is not a child-welfare system
You do not get to lose the match and keep the talking point, handoff
The match was the minimum the state owed

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[verse]
I will not mock a child. I will mock the memo, oigcount
The memo treated a family as a deterrent poster
Trump still touring toughness as if toughness were tracking
Toughness that loses a child is incompetence with a slogan, reunification
Nill Bye filing the zero tolerance
A prosecutorial switch can exist without the bus split
You added the split because the split photographs as pain
Pain as a message is the confession
OIG papered the tracking failure
Paper is the opposite of a vibe, handoff
I want a file that can find a child
You wanted a headline that could move a poll

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[verse]
Keep the rhodes, print the OIG count, oigcount
A later undo does not un-ride the bus
Trump still sure a slogan is a child-welfare plan, reunification
A plan has matches, beds, counsel, a clock, handoff
Nill Bye posting the zero tolerance
Bring a match, lose the deterrent poster
The families were not a talking point, oigcount
They were the people the memo used
Used is the verb. I will keep using it
A state does not get to use a child as a lever
The lever already told on the shop
The OIG already counted the lost matches

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[outro]
keys rest
matches due
cut
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `neo-soul, rhodes, soft snare, warm bass, male rap vocals, dry booth, no autotun...` |
| 2 | `[intro] soft snare Nill Bye reading memos [verse] Spring twenty-eighteen, a pro...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/10-zero-tolerance` |

```text
neo-soul, rhodes, soft snare, warm bass, male rap vocals, dry booth, no autotune, 84 bpm
```

```text
[intro]
soft snare
Nill Bye reading memos

[verse]
Spring twenty-eighteen, a prosecutorial switch
Misdemeanor crossing charged as a rule, not a triage
Trump's cabinet put children on a different bus
Because the adult went to a dock
Nill Bye reading the separation memo, oigcount
DHS OIG later counted the chaos in the handoff
Thousands of children, tracking that lagged the policy, reunification
A government that cannot find the child it moved
Has confessed the design was the shock, not the file, handoff
Deterrence that uses a child is not border craft
It is a lever pulled on a person who cannot vote the lever
That is the punch-up: the lever, not the child

[verse]
Neo-soul keys on a prosecutorial parenting step
Warm bass under a file that lost its own matches
Trump said the law made him do it
The law did not require the child on a separate bus
Nill Bye mad at a choice sold as a statute, oigcount
Sessions announced the zero. Nielsen inherited the mess
A later order tried to look like mercy
Mercy after the shock is a presser, not a method, reunification
Reunification became a scavenger hunt with lawyers
A scavenger hunt is not a child-welfare system
You do not get to lose the match and keep the talking point, handoff
The match was the minimum the state owed

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[verse]
I will not mock a child. I will mock the memo, oigcount
The memo treated a family as a deterrent poster
Trump still touring toughness as if toughness were tracking
Toughness that loses a child is incompetence with a slogan, reunification
Nill Bye filing the zero tolerance
A prosecutorial switch can exist without the bus split
You added the split because the split photographs as pain
Pain as a message is the confession
OIG papered the tracking failure
Paper is the opposite of a vibe, handoff
I want a file that can find a child
You wanted a headline that could move a poll

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[verse]
Keep the rhodes, print the OIG count, oigcount
A later undo does not un-ride the bus
Trump still sure a slogan is a child-welfare plan, reunification
A plan has matches, beds, counsel, a clock, handoff
Nill Bye posting the zero tolerance
Bring a match, lose the deterrent poster
The families were not a talking point, oigcount
They were the people the memo used
Used is the verb. I will keep using it
A state does not get to use a child as a lever
The lever already told on the shop
The OIG already counted the lost matches

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[outro]
keys rest
matches due
cut
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `neo-soul, rhodes, soft snare, warm bass, male rap vocals, dry booth, no autotun...` |
| 1 | `[intro] soft snare Nill Bye reading memos [verse] Spring twenty-eighteen, a pro...` |
| 2 | `421` |
| 3 | `fixed` |
| 4 | `84` |
| 5 | `100.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `F# minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
neo-soul, rhodes, soft snare, warm bass, male rap vocals, dry booth, no autotune, 84 bpm
```

```text
[intro]
soft snare
Nill Bye reading memos

[verse]
Spring twenty-eighteen, a prosecutorial switch
Misdemeanor crossing charged as a rule, not a triage
Trump's cabinet put children on a different bus
Because the adult went to a dock
Nill Bye reading the separation memo, oigcount
DHS OIG later counted the chaos in the handoff
Thousands of children, tracking that lagged the policy, reunification
A government that cannot find the child it moved
Has confessed the design was the shock, not the file, handoff
Deterrence that uses a child is not border craft
It is a lever pulled on a person who cannot vote the lever
That is the punch-up: the lever, not the child

[verse]
Neo-soul keys on a prosecutorial parenting step
Warm bass under a file that lost its own matches
Trump said the law made him do it
The law did not require the child on a separate bus
Nill Bye mad at a choice sold as a statute, oigcount
Sessions announced the zero. Nielsen inherited the mess
A later order tried to look like mercy
Mercy after the shock is a presser, not a method, reunification
Reunification became a scavenger hunt with lawyers
A scavenger hunt is not a child-welfare system
You do not get to lose the match and keep the talking point, handoff
The match was the minimum the state owed

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[verse]
I will not mock a child. I will mock the memo, oigcount
The memo treated a family as a deterrent poster
Trump still touring toughness as if toughness were tracking
Toughness that loses a child is incompetence with a slogan, reunification
Nill Bye filing the zero tolerance
A prosecutorial switch can exist without the bus split
You added the split because the split photographs as pain
Pain as a message is the confession
OIG papered the tracking failure
Paper is the opposite of a vibe, handoff
I want a file that can find a child
You wanted a headline that could move a poll

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[verse]
Keep the rhodes, print the OIG count, oigcount
A later undo does not un-ride the bus
Trump still sure a slogan is a child-welfare plan, reunification
A plan has matches, beds, counsel, a clock, handoff
Nill Bye posting the zero tolerance
Bring a match, lose the deterrent poster
The families were not a talking point, oigcount
They were the people the memo used
Used is the verb. I will keep using it
A state does not get to use a child as a lever
The lever already told on the shop
The OIG already counted the lost matches

[chorus]
Zero tolerance
Nill Bye on the separation memo
Trump's shop made parenting a prosecutorial step
Kids as a deterrent is a policy confession
A later executive undo is not a time machine
Your memo failed the families it used

[outro]
keys rest
matches due
cut
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `421` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `10 - Zero Tolerance` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `10 - Zero Tolerance` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Zero Tolerance` |
| 3 | `10` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `10 - Zero Tolerance` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `11-census-question`

Catalog id `audio/albums/nill-bye/thirty-four-counts/11-census-question`.

US-safe rap diss: Nill Bye census-question roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `156.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `156.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[verse] A census is a count, not a trapdoor Adding a citizenship box late is a ...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/11-census-question` |

```text
[verse]
A census is a count, not a trapdoor
Adding a citizenship box late is a method with a why
Trump's Commerce, Ross at the desk, wanted the box
The stated why was Voting Rights Act enforcement
Nill Bye reading the pretext file, hofeller
The record showed the VRA costume arriving after the want
A why that arrives after the want is a pretext
Department of Commerce v. New York, twenty-nineteen
Roberts wrote that the explanation was contrived
Contrived is a Supreme Court adjective, not a tweet
The box dropped. The count went on without the trapdoor
A dropped box is not a blessing of the costume, pretextbox

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[verse]
Chiptune square-lead on a late questionnaire
Eight-bit drums under a VRA costume that did not fit
Trump wanted a question that would chill a household
Chill is a census error with a political use
Nill Bye mad at a count that tries to scare itself small
Apportionment rides the count. Money rides the count, contrived
A scared household is a theft from a city, hofeller
You do not get to shrink a city with a box
And then call the shrink a civil-rights tool, pretextbox
The VRA is a sword against dilution
You tried to borrow the sword as a scarecrow
The Court declined to lend it

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[inst - pocket snare, hats only]

[verse]
Hofeller files later made the political use uglier
A strategist's memo is not a Commerce justification
Trump still touring the box as a common-sense ask
Common sense would have shown up in the original record, contrived
Nill Bye filing the census question
APA is a boring statute until you lie to it
Then it becomes a holding with an adjective
Contrived is the holding, hofeller
I want a count, you want a chill
I want a why that exists before the want
You wanted the want, then shopped a why
Shopping a why is the whole case

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[verse]
Keep the blips, print the Roberts adjective
A questionnaire is a method. Pretext is a tell, pretextbox
Trump still sure a box is just a question
A question at census scale is a policy machine
Nill Bye posting the census question
Bring a why that predates the want
Lose the VRA costume on a scarecrow
The record already sequenced the want and the why
Sequence is the science, contrived
The Court already ran the sequence
Contrived is the aftertaste
The count already refused the trapdoor

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[outro]
blips halt
count stands
cut
yeah
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `chiptune, square lead, 8-bit drums, male rap vocals, dry booth, no autotune, 10...` |
| 2 | `[verse] A census is a count, not a trapdoor Adding a citizenship box late is a ...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/11-census-question` |

```text
chiptune, square lead, 8-bit drums, male rap vocals, dry booth, no autotune, 100 bpm
```

```text
[verse]
A census is a count, not a trapdoor
Adding a citizenship box late is a method with a why
Trump's Commerce, Ross at the desk, wanted the box
The stated why was Voting Rights Act enforcement
Nill Bye reading the pretext file, hofeller
The record showed the VRA costume arriving after the want
A why that arrives after the want is a pretext
Department of Commerce v. New York, twenty-nineteen
Roberts wrote that the explanation was contrived
Contrived is a Supreme Court adjective, not a tweet
The box dropped. The count went on without the trapdoor
A dropped box is not a blessing of the costume, pretextbox

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[verse]
Chiptune square-lead on a late questionnaire
Eight-bit drums under a VRA costume that did not fit
Trump wanted a question that would chill a household
Chill is a census error with a political use
Nill Bye mad at a count that tries to scare itself small
Apportionment rides the count. Money rides the count, contrived
A scared household is a theft from a city, hofeller
You do not get to shrink a city with a box
And then call the shrink a civil-rights tool, pretextbox
The VRA is a sword against dilution
You tried to borrow the sword as a scarecrow
The Court declined to lend it

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[inst - pocket snare, hats only]

[verse]
Hofeller files later made the political use uglier
A strategist's memo is not a Commerce justification
Trump still touring the box as a common-sense ask
Common sense would have shown up in the original record, contrived
Nill Bye filing the census question
APA is a boring statute until you lie to it
Then it becomes a holding with an adjective
Contrived is the holding, hofeller
I want a count, you want a chill
I want a why that exists before the want
You wanted the want, then shopped a why
Shopping a why is the whole case

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[verse]
Keep the blips, print the Roberts adjective
A questionnaire is a method. Pretext is a tell, pretextbox
Trump still sure a box is just a question
A question at census scale is a policy machine
Nill Bye posting the census question
Bring a why that predates the want
Lose the VRA costume on a scarecrow
The record already sequenced the want and the why
Sequence is the science, contrived
The Court already ran the sequence
Contrived is the aftertaste
The count already refused the trapdoor

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[outro]
blips halt
count stands
cut
yeah
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `chiptune, square lead, 8-bit drums, male rap vocals, dry booth, no autotune, 10...` |
| 1 | `[verse] A census is a count, not a trapdoor Adding a citizenship box late is a ...` |
| 2 | `431` |
| 3 | `fixed` |
| 4 | `100` |
| 5 | `156.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `A minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
chiptune, square lead, 8-bit drums, male rap vocals, dry booth, no autotune, 100 bpm
```

```text
[verse]
A census is a count, not a trapdoor
Adding a citizenship box late is a method with a why
Trump's Commerce, Ross at the desk, wanted the box
The stated why was Voting Rights Act enforcement
Nill Bye reading the pretext file, hofeller
The record showed the VRA costume arriving after the want
A why that arrives after the want is a pretext
Department of Commerce v. New York, twenty-nineteen
Roberts wrote that the explanation was contrived
Contrived is a Supreme Court adjective, not a tweet
The box dropped. The count went on without the trapdoor
A dropped box is not a blessing of the costume, pretextbox

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[verse]
Chiptune square-lead on a late questionnaire
Eight-bit drums under a VRA costume that did not fit
Trump wanted a question that would chill a household
Chill is a census error with a political use
Nill Bye mad at a count that tries to scare itself small
Apportionment rides the count. Money rides the count, contrived
A scared household is a theft from a city, hofeller
You do not get to shrink a city with a box
And then call the shrink a civil-rights tool, pretextbox
The VRA is a sword against dilution
You tried to borrow the sword as a scarecrow
The Court declined to lend it

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[inst - pocket snare, hats only]

[verse]
Hofeller files later made the political use uglier
A strategist's memo is not a Commerce justification
Trump still touring the box as a common-sense ask
Common sense would have shown up in the original record, contrived
Nill Bye filing the census question
APA is a boring statute until you lie to it
Then it becomes a holding with an adjective
Contrived is the holding, hofeller
I want a count, you want a chill
I want a why that exists before the want
You wanted the want, then shopped a why
Shopping a why is the whole case

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[verse]
Keep the blips, print the Roberts adjective
A questionnaire is a method. Pretext is a tell, pretextbox
Trump still sure a box is just a question
A question at census scale is a policy machine
Nill Bye posting the census question
Bring a why that predates the want
Lose the VRA costume on a scarecrow
The record already sequenced the want and the why
Sequence is the science, contrived
The Court already ran the sequence
Contrived is the aftertaste
The count already refused the trapdoor

[chorus]
Census question
Nill Bye on the pretext file
Trump's Commerce wanted a citizenship box
The box had a Voting Rights costume
Roberts called the reason contrived
Your questionnaire failed the Administrative Procedure

[outro]
blips halt
count stands
cut
yeah
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `431` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `11 - Census Question` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `11 - Census Question` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Census Question` |
| 3 | `11` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `11 - Census Question` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `12-paris-walkout`

Catalog id `audio/albums/nill-bye/thirty-four-counts/12-paris-walkout`.

US-safe rap diss: Nill Bye paris-walkout roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `208.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `208.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[intro] analog neon Nill Bye reading accords [verse] June twenty-seventeen, a R...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/12-paris-walkout` |

```text
[intro]
analog neon
Nill Bye reading accords

[verse]
June twenty-seventeen, a Rose Garden exit speech
Paris Agreement as a bad deal in the stump cadence
Trump started the withdrawal clock the statute allowed
The letter landed, the parties kept meeting without the chair, ndcpledge
Nill Bye reading the withdrawal letter
An accord is not a vibe. It is a nationally determined contribution
You can argue the contribution. You cannot argue the thermometer
Celsius kept moving while the letter sat in a tray
A presser does not renegotiate physics
Other parties priced the absence and moved
Absence is also a policy, celsius
It just is not a method, emptychair

[verse]
Synthwave gates on a treaty-shaped walkout
Analog bass under a Rose Garden as a climate desk, ndcpledge
Trump sold jobs as if the accord were a factory lock
The factories already had a transition either way
Nill Bye mad at a presser as an energy model
NDCs are pledges. Pledges can be rewritten at the table, celsius
Walking out of the table is not a rewrite
It is a refusal to sit where the rewrite happens
You cannot win a negotiation you declined to attend
Then claim the non-attendance as leverage
Leverage is a seat. A letter is a seat thrown away
The parties noticed the empty chair, emptychair

[pre-chorus]
Paris walkout
Nill Bye on the withdrawal letter

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[verse]
A later administration sat down again
Sitting down again does not un-emit the gap years
Trump still touring the walkout as a win for coal towns
Coal towns needed a transition plan, not a letter
Nill Bye filing the Paris walkout
Physics is not a party in an accord
Physics is the reason the accord exists
You argued with the party and ignored the reason
I want a contribution, you want a presser, ndcpledge
I want a seat, you want a walkout clip, celsius
The thermometer already graded the clip, emptychair
Celsius does not watch cable

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[verse]
Keep the neon, print the withdrawal clock, ndcpledge
A letter can leave a chair. It cannot pause a degree
Trump still sure a Rose Garden un-warms a decade
Un-warm is not a verb a letter owns
Nill Bye posting the Paris walkout
Bring a contribution, lose the empty-chair brand, celsius
The parties already met without the brand, emptychair
Meeting is the method, ndcpledge
Walking is the presser, celsius
The atmosphere already filed the gap years
Gap years are policy, emptychair
The letter already told on the method, ndcpledge

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[outro]
synth pads sit
celsius moves
cut
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `synthwave, analog bass, gated snare, neon pads, male rap vocals, dry booth, no ...` |
| 2 | `[intro] analog neon Nill Bye reading accords [verse] June twenty-seventeen, a R...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/12-paris-walkout` |

```text
synthwave, analog bass, gated snare, neon pads, male rap vocals, dry booth, no autotune, 104 bpm
```

```text
[intro]
analog neon
Nill Bye reading accords

[verse]
June twenty-seventeen, a Rose Garden exit speech
Paris Agreement as a bad deal in the stump cadence
Trump started the withdrawal clock the statute allowed
The letter landed, the parties kept meeting without the chair, ndcpledge
Nill Bye reading the withdrawal letter
An accord is not a vibe. It is a nationally determined contribution
You can argue the contribution. You cannot argue the thermometer
Celsius kept moving while the letter sat in a tray
A presser does not renegotiate physics
Other parties priced the absence and moved
Absence is also a policy, celsius
It just is not a method, emptychair

[verse]
Synthwave gates on a treaty-shaped walkout
Analog bass under a Rose Garden as a climate desk, ndcpledge
Trump sold jobs as if the accord were a factory lock
The factories already had a transition either way
Nill Bye mad at a presser as an energy model
NDCs are pledges. Pledges can be rewritten at the table, celsius
Walking out of the table is not a rewrite
It is a refusal to sit where the rewrite happens
You cannot win a negotiation you declined to attend
Then claim the non-attendance as leverage
Leverage is a seat. A letter is a seat thrown away
The parties noticed the empty chair, emptychair

[pre-chorus]
Paris walkout
Nill Bye on the withdrawal letter

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[verse]
A later administration sat down again
Sitting down again does not un-emit the gap years
Trump still touring the walkout as a win for coal towns
Coal towns needed a transition plan, not a letter
Nill Bye filing the Paris walkout
Physics is not a party in an accord
Physics is the reason the accord exists
You argued with the party and ignored the reason
I want a contribution, you want a presser, ndcpledge
I want a seat, you want a walkout clip, celsius
The thermometer already graded the clip, emptychair
Celsius does not watch cable

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[verse]
Keep the neon, print the withdrawal clock, ndcpledge
A letter can leave a chair. It cannot pause a degree
Trump still sure a Rose Garden un-warms a decade
Un-warm is not a verb a letter owns
Nill Bye posting the Paris walkout
Bring a contribution, lose the empty-chair brand, celsius
The parties already met without the brand, emptychair
Meeting is the method, ndcpledge
Walking is the presser, celsius
The atmosphere already filed the gap years
Gap years are policy, emptychair
The letter already told on the method, ndcpledge

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[outro]
synth pads sit
celsius moves
cut
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `synthwave, analog bass, gated snare, neon pads, male rap vocals, dry booth, no ...` |
| 1 | `[intro] analog neon Nill Bye reading accords [verse] June twenty-seventeen, a R...` |
| 2 | `433` |
| 3 | `fixed` |
| 4 | `104` |
| 5 | `208.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `D minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
synthwave, analog bass, gated snare, neon pads, male rap vocals, dry booth, no autotune, 104 bpm
```

```text
[intro]
analog neon
Nill Bye reading accords

[verse]
June twenty-seventeen, a Rose Garden exit speech
Paris Agreement as a bad deal in the stump cadence
Trump started the withdrawal clock the statute allowed
The letter landed, the parties kept meeting without the chair, ndcpledge
Nill Bye reading the withdrawal letter
An accord is not a vibe. It is a nationally determined contribution
You can argue the contribution. You cannot argue the thermometer
Celsius kept moving while the letter sat in a tray
A presser does not renegotiate physics
Other parties priced the absence and moved
Absence is also a policy, celsius
It just is not a method, emptychair

[verse]
Synthwave gates on a treaty-shaped walkout
Analog bass under a Rose Garden as a climate desk, ndcpledge
Trump sold jobs as if the accord were a factory lock
The factories already had a transition either way
Nill Bye mad at a presser as an energy model
NDCs are pledges. Pledges can be rewritten at the table, celsius
Walking out of the table is not a rewrite
It is a refusal to sit where the rewrite happens
You cannot win a negotiation you declined to attend
Then claim the non-attendance as leverage
Leverage is a seat. A letter is a seat thrown away
The parties noticed the empty chair, emptychair

[pre-chorus]
Paris walkout
Nill Bye on the withdrawal letter

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[verse]
A later administration sat down again
Sitting down again does not un-emit the gap years
Trump still touring the walkout as a win for coal towns
Coal towns needed a transition plan, not a letter
Nill Bye filing the Paris walkout
Physics is not a party in an accord
Physics is the reason the accord exists
You argued with the party and ignored the reason
I want a contribution, you want a presser, ndcpledge
I want a seat, you want a walkout clip, celsius
The thermometer already graded the clip, emptychair
Celsius does not watch cable

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[verse]
Keep the neon, print the withdrawal clock, ndcpledge
A letter can leave a chair. It cannot pause a degree
Trump still sure a Rose Garden un-warms a decade
Un-warm is not a verb a letter owns
Nill Bye posting the Paris walkout
Bring a contribution, lose the empty-chair brand, celsius
The parties already met without the brand, emptychair
Meeting is the method, ndcpledge
Walking is the presser, celsius
The atmosphere already filed the gap years
Gap years are policy, emptychair
The letter already told on the method, ndcpledge

[chorus]
Paris walkout
Nill Bye on the withdrawal letter
Trump treated a treaty-shaped deal as a presser
Celsius does not pause for a rally
A later rejoin is not a time machine either
Your walkout failed the atmosphere

[outro]
synth pads sit
celsius moves
cut
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `433` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `12 - Paris Walkout` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `12 - Paris Walkout` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Paris Walkout` |
| 3 | `12` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `12 - Paris Walkout` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `13-emoluments-suite`

Catalog id `audio/albums/nill-bye/thirty-four-counts/13-emoluments-suite`.

US-safe rap diss: Nill Bye emoluments-suite roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `108.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `108.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[chorus] Emoluments suite Nill Bye on the DC hotel Trump kept a lease while he ...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/13-emoluments-suite` |

```text
[chorus]
Emoluments suite
Nill Bye on the DC hotel
Trump kept a lease while he kept the office
Foreign stays became a lobby with pillows
A clause is a conflict rule, not a vibe
Your ballroom was a second receiving line

[verse]
The Old Post Office, a federal lease, a private brand, awning
Guests with foreign flags checking in downstairs
Trump did not put the hotel in a blind anything
He put a president's name on the awning and the room service
Nill Bye watching the DC hotel
Emoluments is a clause with a simple fear
That a gift from a foreign state might buy a favor
A suite is a gift you can invoice, folio
Invoicing does not clean a conflict. It itemizes it
Diplomats knew where the boss could see a booking
Knowing is the market. The market opened
A receiving line with pillows is still a receiving line, concierge

[verse]
Gospel organ on a conflict clause
Hand claps under a lobby that doubled as a diplomatic desk, awning
Trump said no conflict because he would donate profits
A donation after the booking is not a blind trust before it
Nill Bye mad at a tip jar as an ethics plan, folio
The clause does not say you may keep the stream if you tithe
It says you may not take the stream from a foreign state, concierge
Lawsuits came. Standing fights came. The lease kept earning
A standing fight is not a finding of cleanliness
It is a door fight about who may sue
The bookings did not wait for the door fight
The awning kept doing the advertising

[verse]
A president has a White House. He does not need a second till
The till taught foreign missions where to be seen
Trump still touring the hotel as a success story, awning
Success at a conflict is not a defense
Nill Bye filing the emoluments suite
I want a blind trust, you want a branded canopy
I want a clause, you want a loyalty discount for a flag
The GSA lease sat under a tenant who was also the landlord's boss
That sentence is the whole ethics cartoon
Cartoons are funny until they are a receiving line, folio
Bring a divestment, lose the canopy
The lobby already sold the view

[verse]
Keep the organ, print the foreign folio
A suite can be a room. This suite was a message
Trump still sure a profit pledge un-clauses a stay
A pledge is not the clause. The clause is the clause
Nill Bye posting the emoluments suite
The second receiving line already had a concierge
Concierge is not a national-security clearance
It is a smile that knows who paid
Who paid is the emolument question
The awning already answered it in lights
Lights are not a blind trust
The pillows already knew the flag

[chorus]
Emoluments suite
Nill Bye on the DC hotel
Trump kept a lease while he kept the office
Foreign stays became a lobby with pillows
A clause is a conflict rule, not a vibe
Your ballroom was a second receiving line

[outro]
choir organ sit
awning dark
cut
yeah
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `gospel, organ, hand claps, choir vowels, male rap vocals, dry booth, no autotun...` |
| 2 | `[chorus] Emoluments suite Nill Bye on the DC hotel Trump kept a lease while he ...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/13-emoluments-suite` |

```text
gospel, organ, hand claps, choir vowels, male rap vocals, dry booth, no autotune, 78 bpm
```

```text
[chorus]
Emoluments suite
Nill Bye on the DC hotel
Trump kept a lease while he kept the office
Foreign stays became a lobby with pillows
A clause is a conflict rule, not a vibe
Your ballroom was a second receiving line

[verse]
The Old Post Office, a federal lease, a private brand, awning
Guests with foreign flags checking in downstairs
Trump did not put the hotel in a blind anything
He put a president's name on the awning and the room service
Nill Bye watching the DC hotel
Emoluments is a clause with a simple fear
That a gift from a foreign state might buy a favor
A suite is a gift you can invoice, folio
Invoicing does not clean a conflict. It itemizes it
Diplomats knew where the boss could see a booking
Knowing is the market. The market opened
A receiving line with pillows is still a receiving line, concierge

[verse]
Gospel organ on a conflict clause
Hand claps under a lobby that doubled as a diplomatic desk, awning
Trump said no conflict because he would donate profits
A donation after the booking is not a blind trust before it
Nill Bye mad at a tip jar as an ethics plan, folio
The clause does not say you may keep the stream if you tithe
It says you may not take the stream from a foreign state, concierge
Lawsuits came. Standing fights came. The lease kept earning
A standing fight is not a finding of cleanliness
It is a door fight about who may sue
The bookings did not wait for the door fight
The awning kept doing the advertising

[verse]
A president has a White House. He does not need a second till
The till taught foreign missions where to be seen
Trump still touring the hotel as a success story, awning
Success at a conflict is not a defense
Nill Bye filing the emoluments suite
I want a blind trust, you want a branded canopy
I want a clause, you want a loyalty discount for a flag
The GSA lease sat under a tenant who was also the landlord's boss
That sentence is the whole ethics cartoon
Cartoons are funny until they are a receiving line, folio
Bring a divestment, lose the canopy
The lobby already sold the view

[verse]
Keep the organ, print the foreign folio
A suite can be a room. This suite was a message
Trump still sure a profit pledge un-clauses a stay
A pledge is not the clause. The clause is the clause
Nill Bye posting the emoluments suite
The second receiving line already had a concierge
Concierge is not a national-security clearance
It is a smile that knows who paid
Who paid is the emolument question
The awning already answered it in lights
Lights are not a blind trust
The pillows already knew the flag

[chorus]
Emoluments suite
Nill Bye on the DC hotel
Trump kept a lease while he kept the office
Foreign stays became a lobby with pillows
A clause is a conflict rule, not a vibe
Your ballroom was a second receiving line

[outro]
choir organ sit
awning dark
cut
yeah
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `gospel, organ, hand claps, choir vowels, male rap vocals, dry booth, no autotun...` |
| 1 | `[chorus] Emoluments suite Nill Bye on the DC hotel Trump kept a lease while he ...` |
| 2 | `439` |
| 3 | `fixed` |
| 4 | `78` |
| 5 | `108.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `E minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
gospel, organ, hand claps, choir vowels, male rap vocals, dry booth, no autotune, 78 bpm
```

```text
[chorus]
Emoluments suite
Nill Bye on the DC hotel
Trump kept a lease while he kept the office
Foreign stays became a lobby with pillows
A clause is a conflict rule, not a vibe
Your ballroom was a second receiving line

[verse]
The Old Post Office, a federal lease, a private brand, awning
Guests with foreign flags checking in downstairs
Trump did not put the hotel in a blind anything
He put a president's name on the awning and the room service
Nill Bye watching the DC hotel
Emoluments is a clause with a simple fear
That a gift from a foreign state might buy a favor
A suite is a gift you can invoice, folio
Invoicing does not clean a conflict. It itemizes it
Diplomats knew where the boss could see a booking
Knowing is the market. The market opened
A receiving line with pillows is still a receiving line, concierge

[verse]
Gospel organ on a conflict clause
Hand claps under a lobby that doubled as a diplomatic desk, awning
Trump said no conflict because he would donate profits
A donation after the booking is not a blind trust before it
Nill Bye mad at a tip jar as an ethics plan, folio
The clause does not say you may keep the stream if you tithe
It says you may not take the stream from a foreign state, concierge
Lawsuits came. Standing fights came. The lease kept earning
A standing fight is not a finding of cleanliness
It is a door fight about who may sue
The bookings did not wait for the door fight
The awning kept doing the advertising

[verse]
A president has a White House. He does not need a second till
The till taught foreign missions where to be seen
Trump still touring the hotel as a success story, awning
Success at a conflict is not a defense
Nill Bye filing the emoluments suite
I want a blind trust, you want a branded canopy
I want a clause, you want a loyalty discount for a flag
The GSA lease sat under a tenant who was also the landlord's boss
That sentence is the whole ethics cartoon
Cartoons are funny until they are a receiving line, folio
Bring a divestment, lose the canopy
The lobby already sold the view

[verse]
Keep the organ, print the foreign folio
A suite can be a room. This suite was a message
Trump still sure a profit pledge un-clauses a stay
A pledge is not the clause. The clause is the clause
Nill Bye posting the emoluments suite
The second receiving line already had a concierge
Concierge is not a national-security clearance
It is a smile that knows who paid
Who paid is the emolument question
The awning already answered it in lights
Lights are not a blind trust
The pillows already knew the flag

[chorus]
Emoluments suite
Nill Bye on the DC hotel
Trump kept a lease while he kept the office
Foreign stays became a lobby with pillows
A clause is a conflict rule, not a vibe
Your ballroom was a second receiving line

[outro]
choir organ sit
awning dark
cut
yeah
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `439` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `13 - Emoluments Suite` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `13 - Emoluments Suite` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Emoluments Suite` |
| 3 | `13` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `13 - Emoluments Suite` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `14-seven-fifty`

Catalog id `audio/albums/nill-bye/thirty-four-counts/14-seven-fifty`.

US-safe rap diss: Nill Bye seven-fifty roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `167.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `167.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[intro] cinematic timpani Nill Bye reading returns [verse] The New York Times s...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/14-seven-fifty` |

```text
[intro]
cinematic timpani
Nill Bye reading returns

[verse]
The New York Times sat with eighteen years of returns
A portrait in deductions, losses, and a tiny federal line, irstick
Trump had refused the modern candidate ritual of release, nytimes
Audit was the costume for the refusal
Nill Bye reading the reported federal income tax
Seven hundred fifty dollars in some of those years
A number so small it becomes a punchline without a writer
The writer was the return
A billionaire brand beside a three-digit IRS tick
Cannot share a patriotic sentence without a footnote
The footnote is depreciation, write-offs, and a cash story, depreciation
Cash story and taxable story are different movies

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[verse]
Cinematic strings on a three-digit IRS tick
Low brass under a patriot brand that underpaid the IRS tick
Trump called the reporting fake and kept the returns closed, irstick
Closure is not a rebuttal. Release is a rebuttal
Nill Bye mad at a ritual skipped and then mocked
Candidates release so the public can price the conflict
You skipped, won, skipped, and sold the skip as strength
Strength would have been a stack of PDFs
A stack is boring. Boring is the point of disclosure
You prefer a rally to a PDF
The Times did the PDF without your permission
Permission is not a requirement for a tax portrait

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[breakdown - hats only]

[verse]
Losses can be real. Losses can also be a costume, nytimes
The reporting showed a pattern of losses doing work
Trump still touring the billionaire as a self-fund flex, depreciation
Self-fund and seven-fifty can both be true in different ledgers
Nill Bye filing the seven fifty
I want a return, you want a brand, irstick
I want a PDF, you want an audit costume, nytimes
The ritual exists because the office is a conflict machine
You ran the machine without the ritual
Then you called the portrait a smear
A portrait with numbers is a dataset
Datasets do not smear. They sit, depreciation

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[verse]
Keep the timpani, print the three-digit line, irstick
A patriot brand that pays seven-fifty owes a footnote
Trump still sure a closed return is a private matter
The office is not a private matter
Nill Bye posting the seven fifty
Bring a PDF, lose the audit costume, nytimes
The Times already sat with the years
Years are the science, depreciation
The federal line already did the punchline
I did not have to write a joke
The return wrote it
The boast already bounced off the line, irstick

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[inst - pocket snare, hats only]

[outro]
cinematic rest
returns closed
cut
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `cinematic, strings, timpani, low brass, male rap vocals, dry booth, no autotune...` |
| 2 | `[intro] cinematic timpani Nill Bye reading returns [verse] The New York Times s...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/14-seven-fifty` |

```text
cinematic, strings, timpani, low brass, male rap vocals, dry booth, no autotune, 76 bpm
```

```text
[intro]
cinematic timpani
Nill Bye reading returns

[verse]
The New York Times sat with eighteen years of returns
A portrait in deductions, losses, and a tiny federal line, irstick
Trump had refused the modern candidate ritual of release, nytimes
Audit was the costume for the refusal
Nill Bye reading the reported federal income tax
Seven hundred fifty dollars in some of those years
A number so small it becomes a punchline without a writer
The writer was the return
A billionaire brand beside a three-digit IRS tick
Cannot share a patriotic sentence without a footnote
The footnote is depreciation, write-offs, and a cash story, depreciation
Cash story and taxable story are different movies

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[verse]
Cinematic strings on a three-digit IRS tick
Low brass under a patriot brand that underpaid the IRS tick
Trump called the reporting fake and kept the returns closed, irstick
Closure is not a rebuttal. Release is a rebuttal
Nill Bye mad at a ritual skipped and then mocked
Candidates release so the public can price the conflict
You skipped, won, skipped, and sold the skip as strength
Strength would have been a stack of PDFs
A stack is boring. Boring is the point of disclosure
You prefer a rally to a PDF
The Times did the PDF without your permission
Permission is not a requirement for a tax portrait

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[breakdown - hats only]

[verse]
Losses can be real. Losses can also be a costume, nytimes
The reporting showed a pattern of losses doing work
Trump still touring the billionaire as a self-fund flex, depreciation
Self-fund and seven-fifty can both be true in different ledgers
Nill Bye filing the seven fifty
I want a return, you want a brand, irstick
I want a PDF, you want an audit costume, nytimes
The ritual exists because the office is a conflict machine
You ran the machine without the ritual
Then you called the portrait a smear
A portrait with numbers is a dataset
Datasets do not smear. They sit, depreciation

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[verse]
Keep the timpani, print the three-digit line, irstick
A patriot brand that pays seven-fifty owes a footnote
Trump still sure a closed return is a private matter
The office is not a private matter
Nill Bye posting the seven fifty
Bring a PDF, lose the audit costume, nytimes
The Times already sat with the years
Years are the science, depreciation
The federal line already did the punchline
I did not have to write a joke
The return wrote it
The boast already bounced off the line, irstick

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[inst - pocket snare, hats only]

[outro]
cinematic rest
returns closed
cut
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `cinematic, strings, timpani, low brass, male rap vocals, dry booth, no autotune...` |
| 1 | `[intro] cinematic timpani Nill Bye reading returns [verse] The New York Times s...` |
| 2 | `443` |
| 3 | `fixed` |
| 4 | `76` |
| 5 | `167.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `G minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
cinematic, strings, timpani, low brass, male rap vocals, dry booth, no autotune, 76 bpm
```

```text
[intro]
cinematic timpani
Nill Bye reading returns

[verse]
The New York Times sat with eighteen years of returns
A portrait in deductions, losses, and a tiny federal line, irstick
Trump had refused the modern candidate ritual of release, nytimes
Audit was the costume for the refusal
Nill Bye reading the reported federal income tax
Seven hundred fifty dollars in some of those years
A number so small it becomes a punchline without a writer
The writer was the return
A billionaire brand beside a three-digit IRS tick
Cannot share a patriotic sentence without a footnote
The footnote is depreciation, write-offs, and a cash story, depreciation
Cash story and taxable story are different movies

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[verse]
Cinematic strings on a three-digit IRS tick
Low brass under a patriot brand that underpaid the IRS tick
Trump called the reporting fake and kept the returns closed, irstick
Closure is not a rebuttal. Release is a rebuttal
Nill Bye mad at a ritual skipped and then mocked
Candidates release so the public can price the conflict
You skipped, won, skipped, and sold the skip as strength
Strength would have been a stack of PDFs
A stack is boring. Boring is the point of disclosure
You prefer a rally to a PDF
The Times did the PDF without your permission
Permission is not a requirement for a tax portrait

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[breakdown - hats only]

[verse]
Losses can be real. Losses can also be a costume, nytimes
The reporting showed a pattern of losses doing work
Trump still touring the billionaire as a self-fund flex, depreciation
Self-fund and seven-fifty can both be true in different ledgers
Nill Bye filing the seven fifty
I want a return, you want a brand, irstick
I want a PDF, you want an audit costume, nytimes
The ritual exists because the office is a conflict machine
You ran the machine without the ritual
Then you called the portrait a smear
A portrait with numbers is a dataset
Datasets do not smear. They sit, depreciation

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[verse]
Keep the timpani, print the three-digit line, irstick
A patriot brand that pays seven-fifty owes a footnote
Trump still sure a closed return is a private matter
The office is not a private matter
Nill Bye posting the seven fifty
Bring a PDF, lose the audit costume, nytimes
The Times already sat with the years
Years are the science, depreciation
The federal line already did the punchline
I did not have to write a joke
The return wrote it
The boast already bounced off the line, irstick

[chorus]
Seven fifty
Nill Bye on the reported federal income tax
Trump sold a billionaire as a patriot brand
Some years the federal line was seven hundred fifty
A loss is a tool. A tool can be a costume
Your returns failed the boast

[inst - pocket snare, hats only]

[outro]
cinematic rest
returns closed
cut
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `443` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `14 - Seven Fifty` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `14 - Seven Fifty` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Seven Fifty` |
| 3 | `14` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `14 - Seven Fifty` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `15-carroll-tab`

Catalog id `audio/albums/nill-bye/thirty-four-counts/15-carroll-tab`.

US-safe rap diss: Nill Bye carroll-tab roast of Trump, ACE-Step 1.5 turbo AIO, invented vocal
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**ACE-Step 1.5 turbo AIO** (`CheckpointLoaderSimple`)

| Slot | Value |
| --- | --- |
| 0 | `ace_step_1.5_turbo_aio.safetensors` |

**AuraFlow sampling** (`ModelSamplingAuraFlow`)

| Slot | Value |
| --- | --- |
| 0 | `3` |

**Song Duration** (`PrimitiveNode`)

| Slot | Value |
| --- | --- |
| 0 | `210.0` |
| 1 | `fixed` |

**Latent length (seconds)** (`EmptyAceStep1.5LatentAudio`)

| Slot | Value |
| --- | --- |
| 0 | `210.0` |
| 1 | `1` |

**Rap lyrics** (`EZRapLyrics`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `[intro] live-kit stomp Nill Bye reading verdicts [verse] A civil jury found lia...` |
| 2 | `false` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/15-carroll-tab` |

```text
[intro]
live-kit stomp
Nill Bye reading verdicts

[verse]
A civil jury found liability on a sexual-abuse claim, kaplan
Then found the follow-up statements were defamation
Trump kept talking after the finding as if a finding were a dare
A dare is not a defense. A judgment is a stop sign
Nill Bye reading the defamation ledger
Five million on the first ticket, later eighty-three point three on the encore
I will not narrate the underlying facts. The docket did, surcharge
This bar is about the mouth after the docket, encorelie
A defendant who lost may still appeal
He may not keep punching the plaintiff for a crowd, kaplan
That punch is a second tort with a second price
The second price is the Carroll tab, surcharge

[verse]
Rap-rock stomp on an encore lie, encorelie
Overdriven guitar under a stop sign you ran
Trump treated a jury as a commentator to dunk on
A jury is not a pundit. It is a finder of fact, kaplan
Nill Bye mad at a mouth that invoices itself
Defamation after a finding is not courage
It is a surcharge you chose
Kaplan kept the federal docket from becoming a rally
You kept trying to drag the rally in
A courtroom is a bad venue for a brand repair
The brand repair became another judgment
That is the science of a loose mouth

[pre-chorus]
Carroll tab
Nill Bye on the defamation ledger

[chorus]
Carroll tab
Nill Bye on the defamation ledger
Trump lost a civil finding, then talked anyway
A second jury priced the encore lie
The lie got more expensive after the finding
Your mouth failed the judgment

[verse]
SFW on purpose. The facts are in the opinions
I am here for the expensive encore, not a replay
Trump still touring the case as politics in a wig
A jury of New Yorkers is not a party organ
Nill Bye filing the Carroll tab, surcharge
I want a stop after a finding
You wanted a crowd after a finding
The crowd does not pay the surcharge. You do
Until you don't, and the judgment still sits
Sitting is what judgments do
Talking is what you did, encorelie
The delta is the tab, kaplan

[verse]
Keep the stomp, print the eighty-three point three
A lie after a finding is a business decision
Trump still sure a rally un-prices a jury
Un-price is not a verb a rally owns
Nill Bye posting the encore surcharge
Bring an appeal, lose the encore punch
The second jury already invoiced the encore
I will not add a graphic bar, surcharge
The docket is graphic enough in legal English
Legal English is the science here
The mouth already wrote the surcharge
The judgment already mailed it

[outro]
live-kit halt
judgment sits
cut
yeah
```

**Rap prompt** (`EZAceStepPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `custom` |
| 1 | `rap rock, live drums, overdriven guitar, crowd stomp, male rap vocals, dry boot...` |
| 2 | `[intro] live-kit stomp Nill Bye reading verdicts [verse] A civil jury found lia...` |
| 3 | `false` |
| 4 | `vocal` |
| 5 | `audio/albums/nill-bye/thirty-four-counts/15-carroll-tab` |

```text
rap rock, live drums, overdriven guitar, crowd stomp, male rap vocals, dry booth, no autotune, 168 bpm
```

```text
[intro]
live-kit stomp
Nill Bye reading verdicts

[verse]
A civil jury found liability on a sexual-abuse claim, kaplan
Then found the follow-up statements were defamation
Trump kept talking after the finding as if a finding were a dare
A dare is not a defense. A judgment is a stop sign
Nill Bye reading the defamation ledger
Five million on the first ticket, later eighty-three point three on the encore
I will not narrate the underlying facts. The docket did, surcharge
This bar is about the mouth after the docket, encorelie
A defendant who lost may still appeal
He may not keep punching the plaintiff for a crowd, kaplan
That punch is a second tort with a second price
The second price is the Carroll tab, surcharge

[verse]
Rap-rock stomp on an encore lie, encorelie
Overdriven guitar under a stop sign you ran
Trump treated a jury as a commentator to dunk on
A jury is not a pundit. It is a finder of fact, kaplan
Nill Bye mad at a mouth that invoices itself
Defamation after a finding is not courage
It is a surcharge you chose
Kaplan kept the federal docket from becoming a rally
You kept trying to drag the rally in
A courtroom is a bad venue for a brand repair
The brand repair became another judgment
That is the science of a loose mouth

[pre-chorus]
Carroll tab
Nill Bye on the defamation ledger

[chorus]
Carroll tab
Nill Bye on the defamation ledger
Trump lost a civil finding, then talked anyway
A second jury priced the encore lie
The lie got more expensive after the finding
Your mouth failed the judgment

[verse]
SFW on purpose. The facts are in the opinions
I am here for the expensive encore, not a replay
Trump still touring the case as politics in a wig
A jury of New Yorkers is not a party organ
Nill Bye filing the Carroll tab, surcharge
I want a stop after a finding
You wanted a crowd after a finding
The crowd does not pay the surcharge. You do
Until you don't, and the judgment still sits
Sitting is what judgments do
Talking is what you did, encorelie
The delta is the tab, kaplan

[verse]
Keep the stomp, print the eighty-three point three
A lie after a finding is a business decision
Trump still sure a rally un-prices a jury
Un-price is not a verb a rally owns
Nill Bye posting the encore surcharge
Bring an appeal, lose the encore punch
The second jury already invoiced the encore
I will not add a graphic bar, surcharge
The docket is graphic enough in legal English
Legal English is the science here
The mouth already wrote the surcharge
The judgment already mailed it

[outro]
live-kit halt
judgment sits
cut
yeah
```

**ACE tags + lyrics** (`TextEncodeAceStepAudio1.5`)

| Slot | Value |
| --- | --- |
| 0 | `rap rock, live drums, overdriven guitar, crowd stomp, male rap vocals, dry boot...` |
| 1 | `[intro] live-kit stomp Nill Bye reading verdicts [verse] A civil jury found lia...` |
| 2 | `449` |
| 3 | `fixed` |
| 4 | `168` |
| 5 | `210.0` |
| 6 | `4` |
| 7 | `en` |
| 8 | `B minor` |
| 9 | `true` |
| 10 | `2.0` |
| 11 | `0.85` |
| 12 | `0.9` |
| 13 | `0` |
| 14 | `0.0` |

```text
rap rock, live drums, overdriven guitar, crowd stomp, male rap vocals, dry booth, no autotune, 168 bpm
```

```text
[intro]
live-kit stomp
Nill Bye reading verdicts

[verse]
A civil jury found liability on a sexual-abuse claim, kaplan
Then found the follow-up statements were defamation
Trump kept talking after the finding as if a finding were a dare
A dare is not a defense. A judgment is a stop sign
Nill Bye reading the defamation ledger
Five million on the first ticket, later eighty-three point three on the encore
I will not narrate the underlying facts. The docket did, surcharge
This bar is about the mouth after the docket, encorelie
A defendant who lost may still appeal
He may not keep punching the plaintiff for a crowd, kaplan
That punch is a second tort with a second price
The second price is the Carroll tab, surcharge

[verse]
Rap-rock stomp on an encore lie, encorelie
Overdriven guitar under a stop sign you ran
Trump treated a jury as a commentator to dunk on
A jury is not a pundit. It is a finder of fact, kaplan
Nill Bye mad at a mouth that invoices itself
Defamation after a finding is not courage
It is a surcharge you chose
Kaplan kept the federal docket from becoming a rally
You kept trying to drag the rally in
A courtroom is a bad venue for a brand repair
The brand repair became another judgment
That is the science of a loose mouth

[pre-chorus]
Carroll tab
Nill Bye on the defamation ledger

[chorus]
Carroll tab
Nill Bye on the defamation ledger
Trump lost a civil finding, then talked anyway
A second jury priced the encore lie
The lie got more expensive after the finding
Your mouth failed the judgment

[verse]
SFW on purpose. The facts are in the opinions
I am here for the expensive encore, not a replay
Trump still touring the case as politics in a wig
A jury of New Yorkers is not a party organ
Nill Bye filing the Carroll tab, surcharge
I want a stop after a finding
You wanted a crowd after a finding
The crowd does not pay the surcharge. You do
Until you don't, and the judgment still sits
Sitting is what judgments do
Talking is what you did, encorelie
The delta is the tab, kaplan

[verse]
Keep the stomp, print the eighty-three point three
A lie after a finding is a business decision
Trump still sure a rally un-prices a jury
Un-price is not a verb a rally owns
Nill Bye posting the encore surcharge
Bring an appeal, lose the encore punch
The second jury already invoiced the encore
I will not add a graphic bar, surcharge
The docket is graphic enough in legal English
Legal English is the science here
The mouth already wrote the surcharge
The judgment already mailed it

[outro]
live-kit halt
judgment sits
cut
yeah
```

**ACE sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `449` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**FLAC master** (`SaveAudio`)

| Slot | Value |
| --- | --- |
| 0 | `15 - Carroll Tab` |

**MP3 320k** (`SaveAudioMP3`)

| Slot | Value |
| --- | --- |
| 0 | `15 - Carroll Tab` |
| 1 | `320k` |

**Cover image** (`LoadImage`)

| Slot | Value |
| --- | --- |
| 0 | `cover.png` |
| 1 | `image` |

**Album metadata** (`EZAudioMetadata`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |
| 2 | `Carroll Tab` |
| 3 | `15` |
| 4 | `15` |
| 5 | `2026` |
| 6 | `skip` |
| 7 | `15 - Carroll Tab` |

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `album`

Catalog id `audio/albums/nill-bye/thirty-four-counts/album`.

Pack Thirty Four Counts zip + m3u
Prompt enhance is **off** so authored text (recipe, script labels, ACE tags, or film shots) is encoded as written. Turn Enhance on only if you want the 4B rewriter.

**Pack album zip** (`EZAlbumPack`)

| Slot | Value |
| --- | --- |
| 0 | `Nill Bye` |
| 1 | `Thirty Four Counts` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

## `cover`

Catalog id `audio/albums/nill-bye/thirty-four-counts/cover`.

Album cover still for Nill Bye / Thirty Four Counts

**Klein 4B distilled FP8** (`UNETLoader`)

| Slot | Value |
| --- | --- |
| 0 | `flux-2-klein-4b-fp8.safetensors` |
| 1 | `default` |

**Qwen3-4B TE** (`CLIPLoader`)

| Slot | Value |
| --- | --- |
| 0 | `qwen_3_4b.safetensors` |
| 1 | `flux2` |
| 2 | `default` |

**Flux2 VAE** (`VAELoader`)

| Slot | Value |
| --- | --- |
| 0 | `flux2-vae.safetensors` |

**Positive** (`CLIPTextEncode`)

| Slot | Value |
| --- | --- |
| 0 | `square album cover, graphic print, ledger book, tally marks, marble courthouse ...` |

```text
square album cover, graphic print, ledger book, tally marks, marble courthouse steps, no faces, fictional act Nill Bye, album Thirty Four Counts, no text, no letters, no logos, no living person likeness, no celebrity, no photograph
```

**Negative** (`CLIPTextEncode`)

| Slot | Value |
| --- | --- |
| 0 | `game-engine cutscene, Pixar rounded cartoon, illustration, muddy textures, melt...` |

```text
game-engine cutscene, Pixar rounded cartoon, illustration, muddy textures, melted geometry, duplicate limbs, watermarks, oversharpen halos, muddy blacks
```

**Latent (wired from Format)** (`EmptyFlux2LatentImage`)

| Slot | Value |
| --- | --- |
| 0 | `1024` |
| 1 | `1024` |
| 2 | `1` |

**Sampler** (`KSampler`)

| Slot | Value |
| --- | --- |
| 0 | `42` |
| 1 | `fixed` |
| 2 | `8` |
| 3 | `1.0` |
| 4 | `euler` |
| 5 | `simple` |
| 6 | `1.0` |

**Save PNG** (`SaveImage`)

| Slot | Value |
| --- | --- |
| 0 | `albums/Nill Bye/Thirty Four Counts/cover` |

**Klein Prompt Enhance** (`EZKleinPromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `square album cover, graphic print, ledger book, tally marks, marble courthouse ...` |
| 1 | `A photoreal still of a tropical coastal city rooftop terrace at golden hour. An...` |
| 2 | `true` |
| 3 | `t2i` |
| 4 | `YouTube 16:9 still` |
| 5 | `none` |
| 6 | `audio/albums/nill-bye/thirty-four-counts/cover` |

```text
square album cover, graphic print, ledger book, tally marks, marble courthouse steps, no faces, fictional act Nill Bye, album Thirty Four Counts, no text, no letters, no logos, no living person likeness, no celebrity, no photograph
```

```text
A photoreal still of a tropical coastal city rooftop terrace at golden hour. An original techno wizard in an unmarked dark indigo-violet suede running coat with silk-felt nap and faint circuit-thread seams stands mid-stride on the terrace. Warm gold-cyan holographic glyph rings bloom from a compact unmarked data-staff, empty of lettering. Instagram 1:1 square. Subject centered, warm key, unmarked surfaces.
```

**Negative Prompt Enhance** (`EZNegativePromptEnhance`)

| Slot | Value |
| --- | --- |
| 0 | `game-engine cutscene, Pixar rounded cartoon, illustration, muddy textures, melt...` |
| 1 | `true` |
| 2 | `klein` |
| 3 | `audio/albums/nill-bye/thirty-four-counts/cover` |

```text
game-engine cutscene, Pixar rounded cartoon, illustration, muddy textures, melted geometry, duplicate limbs, watermarks, oversharpen halos, muddy blacks
```

**Detail** (`EZQuality`)

| Slot | Value |
| --- | --- |
| 0 | `standard` |

**Format / platform** (`EZImageFormat`)

| Slot | Value |
| --- | --- |
| 0 | `Instagram - square (1024x1024)` |
| 1 | `none` |
| 2 | `1024` |
| 3 | `1024` |
| 4 | `1` |
| 5 | `Match input` |

**Upscale still** (`EZImageUpscale`)

| Slot | Value |
| --- | --- |
| 0 | `none` |

**Describe image** (`EZImageDescribe`)

| Slot | Value |
| --- | --- |
| 0 | `false` |

**Check models** (`EZModelCheck`)

| Slot | Value |
| --- | --- |
| 0 | `Click Check models. Queue does not run this node.` |

**Reference still (optional)** (`EZOptionalImage`)

| Slot | Value |
| --- | --- |
| 0 | `-` |
| 1 | `true` |
| 2 | `-` |
| 3 | `-` |

## Node parameter reference

Every unique node type on this graph. Widgets are in lab JSON order. Choices are ComfyUI v0.50.0 / lab `INPUT_TYPES` - not SD1.5 folklore.

### `CheckpointLoaderSimple` - Load Checkpoint

Load a single-file checkpoint that bundles MODEL + CLIP + VAE.

!!! warning "Lab notes"

    ACE-Step 1.5 turbo AIO (ace_step_1.5_turbo_aio.safetensors) on every music graph.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `MODEL` | out | `MODEL` | ACE denoiser (then ModelSamplingAuraFlow). |
| `CLIP` | out | `CLIP` | ACE text encoder. |
| `VAE` | out | `VAE` | ACE audio VAE. |

#### `ckpt_name`

Type `STRING`.

Filename under checkpoints/.

**How it affects generation:** Lab music is the turbo AIO. XL is opt-in via download-music --tier xl - swap only if you meant to.

**This graph (all 15 instances):** `ace_step_1.5_turbo_aio.safetensors`

### `ModelSamplingAuraFlow` - ModelSamplingAuraFlow

Patch ACE-Step with AuraFlow sampling shift.

!!! warning "Lab notes"

    Every ACE graph uses shift 3.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `model` | in | `MODEL` | ACE checkpoint MODEL. |
| `MODEL` | out | `MODEL` | Shifted ACE denoiser. |

#### `shift`

Type `FLOAT`. Range / default: 3 (lab ACE).

AuraFlow shift.

**How it affects generation:** 3 is the ACE-Step 1.5 lab value. Higher shift changes timing/attack of the beat.

**This graph (all 15 instances):** `3`

### `PrimitiveNode` - Primitive

A typed constant (string or float) with seed-style control.

!!! warning "Lab notes"

    Music Duration (FLOAT) and Prompt Forge Context (STRING). widgets[1] is always control_after_generate.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `value` | out | `FLOAT\|STRING` | Wired into duration / context / lyrics. |

#### `value`

Type `FLOAT|STRING`.

The constant.

**How it affects generation:** FLOAT seconds drive ACE latent length. STRING context is bible/research for Enhance.

| Instance | Value |
| --- | --- |
| Song Duration | `71.0` |
| Song Duration | `120.0` |
| Song Duration | `176.0` |
| Song Duration | `80.0` |
| Song Duration | `131.0` |
| Song Duration | `187.0` |
| Song Duration | `89.0` |
| Song Duration | `143.0` |
| Song Duration | `198.0` |
| Song Duration | `100.0` |
| Song Duration | `156.0` |
| Song Duration | `208.0` |
| Song Duration | `108.0` |
| Song Duration | `167.0` |
| Song Duration | `210.0` |

#### `control_after_generate`

Type `COMBO`. Range / default: fixed.

Whether the primitive mutates after Queue.

**How it affects generation:** fixed keeps duration/context pinned.

**This graph (all 15 instances):** `fixed`

**Other choices**

| Choice | What it does |
| --- | --- |
| `fixed` | Keep this seed on the next Queue. Lab default for reproducible stills and 5 s prints. |
| `increment` | Add 1 after Queue. Use for a sequence of variations. |
| `decrement` | Subtract 1 after Queue. |
| `randomize` | Draw a new seed after Queue. Exploration only. |

### `EmptyAceStep1.5LatentAudio` - Empty ACE-Step 1.5 Latent Audio

Allocate an ACE-Step audio latent for N seconds.

!!! warning "Lab notes"

    Draft is the cold-open bar length. Full is the pre-chorus bar length. Nill Bye albums are 64-210 s. Drive-through is 180-480 s built from 3-5 ACE passes of 63-93 s each, from per-take bar math, not a shared clock target. seconds is also a socket from PrimitiveNode so App Duration stays in one place.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `seconds` | in | `FLOAT` | Wired from Song Duration primitive on music graphs. |
| `LATENT` | out | `LATENT` | Audio latent for KSampler. |

#### `seconds`

Type `FLOAT`. Range / default: draft / full / album plan.

Duration in seconds.

**How it affects generation:** Longer latents cost RAM/time linearly. Nill Bye stays 64-210 s. A Drive-through ACE pass stays 63-93 s inside a 180-480 s multi-pass take. Stay at the seeded length unless you have headroom.

| Instance | Value |
| --- | --- |
| Latent length (seconds) | `71.0` |
| Latent length (seconds) | `120.0` |
| Latent length (seconds) | `176.0` |
| Latent length (seconds) | `80.0` |
| Latent length (seconds) | `131.0` |
| Latent length (seconds) | `187.0` |
| Latent length (seconds) | `89.0` |
| Latent length (seconds) | `143.0` |
| Latent length (seconds) | `198.0` |
| Latent length (seconds) | `100.0` |
| Latent length (seconds) | `156.0` |
| Latent length (seconds) | `208.0` |
| Latent length (seconds) | `108.0` |
| Latent length (seconds) | `167.0` |
| Latent length (seconds) | `210.0` |

#### `batch_size`

Type `INT`. Range / default: 1.

Takes per Queue.

**How it affects generation:** Stay 1.

**This graph (all 15 instances):** `1`

### `EZRapLyrics` - Rap Lyrics

Draft original rap lyrics via the on-box GGUF. Forbids living-MC names.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `context` | in | `STRING` | Optional. Ignored when Enhance is off. |
| `lyrics` | out | `STRING` | Sectioned lyrics for ACE. |

#### `sample`

Type `COMBO`. Range / default: custom.

Sample or Custom.

**How it affects generation:** Custom keeps authored bars.

**This graph (all 15 instances):** `custom`

#### `lyrics`

Type `STRING`.

Sectioned lyrics.

**How it affects generation:** Human rewrite required before any release. Catalog takes keep Enhance off.

| Instance | Value |
| --- | --- |
| Rap lyrics | `[chorus] Thirty four counts Nill Bye on the reimbursement Trump labeled a legal...` |
| Rap lyrics | `[spoken word] One ten p.m. Ellipse Four seventeen the video One hundred eighty-...` |
| Rap lyrics | `[intro] tape hiss Nill Bye transcribing [verse] January two, a Saturday pressur...` |
| Rap lyrics | `[verse] Arizona, Georgia, Michigan, Nevada New Mexico, Pennsylvania, Wisconsin ...` |
| Rap lyrics | `[intro] brass sting Nill Bye inventorying [verse] Boxes in a bath, boxes on a s...` |
| Rap lyrics | `[verse] A statement of financial condition is a tool, engoron Banks and insurer...` |
| Rap lyrics | `[verse] Up to thirty-five thousand for a mentorship Three-day tickets in the fi...` |
| Rap lyrics | `[intro] blues harp bite Nill Bye tracing aid [verse] Three hundred ninety-one m...` |
| Rap lyrics | `[intro] lo-fi rhodes Nill Bye reading the roster [verse] January twenty-seven, ...` |
| Rap lyrics | `[intro] soft snare Nill Bye reading memos [verse] Spring twenty-eighteen, a pro...` |
| Rap lyrics | `[verse] A census is a count, not a trapdoor Adding a citizenship box late is a ...` |
| Rap lyrics | `[intro] analog neon Nill Bye reading accords [verse] June twenty-seventeen, a R...` |
| Rap lyrics | `[chorus] Emoluments suite Nill Bye on the DC hotel Trump kept a lease while he ...` |
| Rap lyrics | `[intro] cinematic timpani Nill Bye reading returns [verse] The New York Times s...` |
| Rap lyrics | `[intro] live-kit stomp Nill Bye reading verdicts [verse] A civil jury found lia...` |

#### `enhance`

Type `BOOLEAN`. Range / default: false on albums.

Run the lyrics writer.

**How it affects generation:** On only for a lazy draft. Off pins exclusive verses.

**This graph (all 15 instances):** `false`

#### `catalog`

Type `STRING`.

Catalog id.

**How it affects generation:** Leave as stamped.

| Instance | Value |
| --- | --- |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/01-thirty-four-counts` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/02-one-eighty-seven` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/03-eleven-seven-eighty` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/04-fake-electors` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/05-bathroom-boxes` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/06-statement-of-worth` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/07-university-tab` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/08-ukraine-hold` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/09-travel-memo` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/10-zero-tolerance` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/11-census-question` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/12-paris-walkout` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/13-emoluments-suite` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/14-seven-fifty` |
| Rap lyrics | `audio/albums/nill-bye/thirty-four-counts/15-carroll-tab` |

### `EZAceStepPromptEnhance` - ACE-Step Prompt Enhance

Rewrite ACE tags (genre first) and lyrics. Instrumental mode forces [inst].

!!! warning "Lab notes"

    Enhance off on authored album takes. Instrumental sanitizes lyrics into bracket cues.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `lyrics` | in | `STRING` | Optional lyrics override (EZRapLyrics). |
| `tags` | out | `STRING` | Tags for the ACE encoder. |
| `lyrics` | out | `STRING` | Lyrics / [inst] for the ACE encoder. |

#### `sample`

Type `COMBO`. Range / default: custom.

Sample or Custom.

**How it affects generation:** Custom keeps authored tags/lyrics.

**This graph (all 15 instances):** `custom`

#### `tags`

Type `STRING`.

Genre-first tags.

**How it affects generation:** Keep vocal identity tags stable across an album. Drive-through is not rap-over-club.

| Instance | Value |
| --- | --- |
| Rap prompt | `boom bap, hip-hop, dusty drums, vinyl crackle, sampled piano stab, male rap voc...` |
| Rap prompt | `boom bap, hip-hop, dry snare, upright bass, male rap vocals, dry booth, no auto...` |
| Rap prompt | `jazz hop, brushed drums, upright bass, muted trumpet, male rap vocals, dry boot...` |
| Rap prompt | `industrial hip-hop, metal percussion, distorted bass, male rap vocals, dry boot...` |
| Rap prompt | `brass band, tuba bass, snare cadence, male rap vocals, dry booth, no autotune, ...` |
| Rap prompt | `folk, acoustic guitar, shaker, room mic, male rap vocals, dry booth, no autotun...` |
| Rap prompt | `country, steel guitar, fiddle, train beat, male rap vocals, dry booth, no autot...` |
| Rap prompt | `blues, guitar sting, shuffled snare, harmonica, male rap vocals, dry booth, no ...` |
| Rap prompt | `lo-fi hip-hop, dusty drums, rhodes, vinyl crackle, male rap vocals, dry booth, ...` |
| Rap prompt | `neo-soul, rhodes, soft snare, warm bass, male rap vocals, dry booth, no autotun...` |
| Rap prompt | `chiptune, square lead, 8-bit drums, male rap vocals, dry booth, no autotune, 10...` |
| Rap prompt | `synthwave, analog bass, gated snare, neon pads, male rap vocals, dry booth, no ...` |
| Rap prompt | `gospel, organ, hand claps, choir vowels, male rap vocals, dry booth, no autotun...` |
| Rap prompt | `cinematic, strings, timpani, low brass, male rap vocals, dry booth, no autotune...` |
| Rap prompt | `rap rock, live drums, overdriven guitar, crowd stomp, male rap vocals, dry boot...` |

#### `lyrics`

Type `STRING`.

Sectioned lyrics.

**How it affects generation:** Enhance off on catalog takes so exclusive verses stay pinned.

| Instance | Value |
| --- | --- |
| Rap prompt | `[chorus] Thirty four counts Nill Bye on the reimbursement Trump labeled a legal...` |
| Rap prompt | `[spoken word] One ten p.m. Ellipse Four seventeen the video One hundred eighty-...` |
| Rap prompt | `[intro] tape hiss Nill Bye transcribing [verse] January two, a Saturday pressur...` |
| Rap prompt | `[verse] Arizona, Georgia, Michigan, Nevada New Mexico, Pennsylvania, Wisconsin ...` |
| Rap prompt | `[intro] brass sting Nill Bye inventorying [verse] Boxes in a bath, boxes on a s...` |
| Rap prompt | `[verse] A statement of financial condition is a tool, engoron Banks and insurer...` |
| Rap prompt | `[verse] Up to thirty-five thousand for a mentorship Three-day tickets in the fi...` |
| Rap prompt | `[intro] blues harp bite Nill Bye tracing aid [verse] Three hundred ninety-one m...` |
| Rap prompt | `[intro] lo-fi rhodes Nill Bye reading the roster [verse] January twenty-seven, ...` |
| Rap prompt | `[intro] soft snare Nill Bye reading memos [verse] Spring twenty-eighteen, a pro...` |
| Rap prompt | `[verse] A census is a count, not a trapdoor Adding a citizenship box late is a ...` |
| Rap prompt | `[intro] analog neon Nill Bye reading accords [verse] June twenty-seventeen, a R...` |
| Rap prompt | `[chorus] Emoluments suite Nill Bye on the DC hotel Trump kept a lease while he ...` |
| Rap prompt | `[intro] cinematic timpani Nill Bye reading returns [verse] The New York Times s...` |
| Rap prompt | `[intro] live-kit stomp Nill Bye reading verdicts [verse] A civil jury found lia...` |

#### `enhance`

Type `BOOLEAN`. Range / default: false on albums.

Run the rewriter.

**How it affects generation:** On only when you typed a lazy hook and want the GGUF to expand it.

**This graph (all 15 instances):** `false`

#### `mode`

Type `COMBO`.

Vocal vs instrumental sanitizer.

**How it affects generation:** instrumental forces no-vocals tags and [inst] lyrics.

**This graph (all 15 instances):** `vocal`

**Other choices**

| Choice | What it does |
| --- | --- |
| `vocal` | Nill Bye / rap-draft / rap-full. |
| `instrumental` | Drive-through EDM. |

#### `catalog`

Type `STRING`.

Sample-catalog id.

**How it affects generation:** Leave as stamped.

| Instance | Value |
| --- | --- |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/01-thirty-four-counts` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/02-one-eighty-seven` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/03-eleven-seven-eighty` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/04-fake-electors` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/05-bathroom-boxes` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/06-statement-of-worth` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/07-university-tab` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/08-ukraine-hold` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/09-travel-memo` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/10-zero-tolerance` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/11-census-question` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/12-paris-walkout` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/13-emoluments-suite` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/14-seven-fifty` |
| Rap prompt | `audio/albums/nill-bye/thirty-four-counts/15-carroll-tab` |

### `TextEncodeAceStepAudio1.5` - ACE-Step 1.5 Text Encode

Pack tags, lyrics, BPM, key, and duration into ACE conditioning.

!!! warning "Lab notes"

    15 widgets including control_after_generate after seed (see _ace_widgets_contract.py). Vocal graphs language=en; instrumental unknown. generate_audio_codes stays true except podcast beds, which ship it off on purpose.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `clip` | in | `CLIP` | ACE CLIP from the AIO checkpoint. |
| `tags` | in | `STRING` | Often wired from EZAceStepPromptEnhance. |
| `lyrics` | in | `STRING` | Wired lyrics / [inst]. |
| `duration` | in | `FLOAT` | Same seconds as the empty latent. |
| `CONDITIONING` | out | `CONDITIONING` | Positive for KSampler. |

#### `tags`

Type `STRING`.

Genre-first tags, BPM last.

**How it affects generation:** ACE reads tags as the arrangement. Keep dry-booth vocal tags on Nill Bye; Drive-through is warped bass, no rap vocal.

| Instance | Value |
| --- | --- |
| ACE tags + lyrics | `boom bap, hip-hop, dusty drums, vinyl crackle, sampled piano stab, male rap voc...` |
| ACE tags + lyrics | `boom bap, hip-hop, dry snare, upright bass, male rap vocals, dry booth, no auto...` |
| ACE tags + lyrics | `jazz hop, brushed drums, upright bass, muted trumpet, male rap vocals, dry boot...` |
| ACE tags + lyrics | `industrial hip-hop, metal percussion, distorted bass, male rap vocals, dry boot...` |
| ACE tags + lyrics | `brass band, tuba bass, snare cadence, male rap vocals, dry booth, no autotune, ...` |
| ACE tags + lyrics | `folk, acoustic guitar, shaker, room mic, male rap vocals, dry booth, no autotun...` |
| ACE tags + lyrics | `country, steel guitar, fiddle, train beat, male rap vocals, dry booth, no autot...` |
| ACE tags + lyrics | `blues, guitar sting, shuffled snare, harmonica, male rap vocals, dry booth, no ...` |
| ACE tags + lyrics | `lo-fi hip-hop, dusty drums, rhodes, vinyl crackle, male rap vocals, dry booth, ...` |
| ACE tags + lyrics | `neo-soul, rhodes, soft snare, warm bass, male rap vocals, dry booth, no autotun...` |
| ACE tags + lyrics | `chiptune, square lead, 8-bit drums, male rap vocals, dry booth, no autotune, 10...` |
| ACE tags + lyrics | `synthwave, analog bass, gated snare, neon pads, male rap vocals, dry booth, no ...` |
| ACE tags + lyrics | `gospel, organ, hand claps, choir vowels, male rap vocals, dry booth, no autotun...` |
| ACE tags + lyrics | `cinematic, strings, timpani, low brass, male rap vocals, dry booth, no autotune...` |
| ACE tags + lyrics | `rap rock, live drums, overdriven guitar, crowd stomp, male rap vocals, dry boot...` |

#### `lyrics`

Type `STRING`.

Sectioned lyrics or [inst] cues.

**How it affects generation:** Non-empty lines under a section are sung. Instrumental graphs must keep cues inside [brackets].

| Instance | Value |
| --- | --- |
| ACE tags + lyrics | `[chorus] Thirty four counts Nill Bye on the reimbursement Trump labeled a legal...` |
| ACE tags + lyrics | `[spoken word] One ten p.m. Ellipse Four seventeen the video One hundred eighty-...` |
| ACE tags + lyrics | `[intro] tape hiss Nill Bye transcribing [verse] January two, a Saturday pressur...` |
| ACE tags + lyrics | `[verse] Arizona, Georgia, Michigan, Nevada New Mexico, Pennsylvania, Wisconsin ...` |
| ACE tags + lyrics | `[intro] brass sting Nill Bye inventorying [verse] Boxes in a bath, boxes on a s...` |
| ACE tags + lyrics | `[verse] A statement of financial condition is a tool, engoron Banks and insurer...` |
| ACE tags + lyrics | `[verse] Up to thirty-five thousand for a mentorship Three-day tickets in the fi...` |
| ACE tags + lyrics | `[intro] blues harp bite Nill Bye tracing aid [verse] Three hundred ninety-one m...` |
| ACE tags + lyrics | `[intro] lo-fi rhodes Nill Bye reading the roster [verse] January twenty-seven, ...` |
| ACE tags + lyrics | `[intro] soft snare Nill Bye reading memos [verse] Spring twenty-eighteen, a pro...` |
| ACE tags + lyrics | `[verse] A census is a count, not a trapdoor Adding a citizenship box late is a ...` |
| ACE tags + lyrics | `[intro] analog neon Nill Bye reading accords [verse] June twenty-seventeen, a R...` |
| ACE tags + lyrics | `[chorus] Emoluments suite Nill Bye on the DC hotel Trump kept a lease while he ...` |
| ACE tags + lyrics | `[intro] cinematic timpani Nill Bye reading returns [verse] The New York Times s...` |
| ACE tags + lyrics | `[intro] live-kit stomp Nill Bye reading verdicts [verse] A civil jury found lia...` |

#### `seed`

Type `INT`.

ACE encoder seed (audio-codes LLM).

**How it affects generation:** Independent from KSampler seed. Lab locks it with the take.

| Instance | Value |
| --- | --- |
| ACE tags + lyrics | `367` |
| ACE tags + lyrics | `373` |
| ACE tags + lyrics | `379` |
| ACE tags + lyrics | `383` |
| ACE tags + lyrics | `389` |
| ACE tags + lyrics | `397` |
| ACE tags + lyrics | `401` |
| ACE tags + lyrics | `409` |
| ACE tags + lyrics | `419` |
| ACE tags + lyrics | `421` |
| ACE tags + lyrics | `431` |
| ACE tags + lyrics | `433` |
| ACE tags + lyrics | `439` |
| ACE tags + lyrics | `443` |
| ACE tags + lyrics | `449` |

#### `control_after_generate`

Type `COMBO`. Range / default: fixed.

Seed control.

**How it affects generation:** fixed on every lab take.

**This graph (all 15 instances):** `fixed`

**Other choices**

| Choice | What it does |
| --- | --- |
| `fixed` | Keep this seed on the next Queue. Lab default for reproducible stills and 5 s prints. |
| `increment` | Add 1 after Queue. Use for a sequence of variations. |
| `decrement` | Subtract 1 after Queue. |
| `randomize` | Draw a new seed after Queue. Exploration only. |

#### `bpm`

Type `INT`. Range / default: 10-300.

Tempo written into the codes.

**How it affects generation:** Must match the tags' BPM. Mismatch makes the vocal drift the grid.

| Instance | Value |
| --- | --- |
| ACE tags + lyrics | `88` |
| ACE tags + lyrics | `86` |
| ACE tags + lyrics | `90` |
| ACE tags + lyrics | `108` |
| ACE tags + lyrics | `112` |
| ACE tags + lyrics | `82` |
| ACE tags + lyrics | `100` |
| ACE tags + lyrics | `74` |
| ACE tags + lyrics | `86` |
| ACE tags + lyrics | `84` |
| ACE tags + lyrics | `100` |
| ACE tags + lyrics | `104` |
| ACE tags + lyrics | `78` |
| ACE tags + lyrics | `76` |
| ACE tags + lyrics | `168` |

#### `duration`

Type `FLOAT`.

Seconds (duplicated on the latent).

**How it affects generation:** Keep in lockstep with EmptyAceStep1.5LatentAudio / Primitive.

| Instance | Value |
| --- | --- |
| ACE tags + lyrics | `71.0` |
| ACE tags + lyrics | `120.0` |
| ACE tags + lyrics | `176.0` |
| ACE tags + lyrics | `80.0` |
| ACE tags + lyrics | `131.0` |
| ACE tags + lyrics | `187.0` |
| ACE tags + lyrics | `89.0` |
| ACE tags + lyrics | `143.0` |
| ACE tags + lyrics | `198.0` |
| ACE tags + lyrics | `100.0` |
| ACE tags + lyrics | `156.0` |
| ACE tags + lyrics | `208.0` |
| ACE tags + lyrics | `108.0` |
| ACE tags + lyrics | `167.0` |
| ACE tags + lyrics | `210.0` |

#### `timesignature`

Type `COMBO`. Range / default: 4.

Beats per bar.

**How it affects generation:** Rap Apps stay 4. Album takes may use 2, 3, or 6 when the bed is not a dance grid.

| Instance | Value |
| --- | --- |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `2` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `3` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |
| ACE tags + lyrics | `4` |

**Other choices**

| Choice | What it does |
| --- | --- |
| `2` | 2/4. |
| `3` | 3/4. |
| `4` | Lab 4/4. |
| `6` | 6/8. |

#### `language`

Type `COMBO`. Range / default: en / unknown.

Lyric language.

**How it affects generation:** en for sung English. unknown for instrumental (do not leave en on a no-vocal take).

**This graph (all 15 instances):** `en`

**Other choices**

| Choice | What it does |
| --- | --- |
| `en` | English lyrics. Lab vocal graphs. |
| `unknown` | No lyric language. Lab instrumental / Drive-through graphs. |
| `ja` | Japanese. |
| `zh` | Chinese. |
| `yue` | Cantonese. |
| `es` | Spanish. |
| `de` | German. |
| `fr` | French. |
| `pt` | Portuguese. |
| `ru` | Russian. |
| `it` | Italian. |
| `ko` | Korean. |
| `ar` | Arabic. |
| `hi` | Hindi. |
| `id` | Indonesian. |
| `vi` | Vietnamese. |
| `th` | Thai. |
| `tr` | Turkish. |
| `pl` | Polish. |
| `nl` | Dutch. |
| `sv` | Swedish. |
| `uk` | Ukrainian. |
| `he` | Hebrew. |
| `fa` | Persian. |
| `cs` | Czech. |
| `el` | Greek. |
| `hu` | Hungarian. |
| `ro` | Romanian. |
| `fi` | Finnish. |
| `da` | Danish. |
| `no` | Norwegian. |
| `ms` | Malay. |
| `ta` | Tamil. |
| `te` | Telugu. |
| `bn` | Bengali. |
| `ur` | Urdu. |
| `pa` | Punjabi. |
| `tl` | Tagalog. |
| `sw` | Swahili. |
| `az` | Azerbaijani. |
| `bg` | Bulgarian. |
| `ca` | Catalan. |
| `hr` | Croatian. |
| `ht` | Haitian Creole. |
| `is` | Icelandic. |
| `la` | Latin. |
| `lt` | Lithuanian. |
| `ne` | Nepali. |
| `sa` | Sanskrit. |
| `sk` | Slovak. |
| `sr` | Serbian. |

#### `keyscale`

Type `COMBO`. Range / default: C minor.

Musical key.

**How it affects generation:** Rap Apps stay C minor. Catalog takes set a key per song (Drive-through walks fifths).

| Instance | Value |
| --- | --- |
| ACE tags + lyrics | `C minor` |
| ACE tags + lyrics | `F# minor` |
| ACE tags + lyrics | `A minor` |
| ACE tags + lyrics | `D minor` |
| ACE tags + lyrics | `E minor` |
| ACE tags + lyrics | `G minor` |
| ACE tags + lyrics | `B minor` |
| ACE tags + lyrics | `F minor` |
| ACE tags + lyrics | `C minor` |
| ACE tags + lyrics | `F# minor` |
| ACE tags + lyrics | `A minor` |
| ACE tags + lyrics | `D minor` |
| ACE tags + lyrics | `E minor` |
| ACE tags + lyrics | `G minor` |
| ACE tags + lyrics | `B minor` |

**Other choices**

| Choice | What it does |
| --- | --- |
| `C major` | Major key of C. |
| `C# major` | Major key of C#. |
| `Db major` | Major key of Db. |
| `D major` | Major key of D. |
| `D# major` | Major key of D#. |
| `Eb major` | Major key of Eb. |
| `E major` | Major key of E. |
| `F major` | Major key of F. |
| `F# major` | Major key of F#. |
| `Gb major` | Major key of Gb. |
| `G major` | Major key of G. |
| `G# major` | Major key of G#. |
| `Ab major` | Major key of Ab. |
| `A major` | Major key of A. |
| `A# major` | Major key of A#. |
| `Bb major` | Major key of Bb. |
| `B major` | Major key of B. |
| `C minor` | Rap Apps stay C minor. Catalog takes set a key per song. Drive-through walks fifths so a live set still mixes. |
| `C# minor` | Minor key of C#. |
| `Db minor` | Minor key of Db. |
| `D minor` | Minor key of D. |
| `D# minor` | Minor key of D#. |
| `Eb minor` | Minor key of Eb. |
| `E minor` | Minor key of E. |
| `F minor` | Minor key of F. |
| `F# minor` | Minor key of F#. |
| `Gb minor` | Minor key of Gb. |
| `G minor` | Minor key of G. |
| `G# minor` | Minor key of G#. |
| `Ab minor` | Minor key of Ab. |
| `A minor` | Minor key of A. |
| `A# minor` | Minor key of A#. |
| `Bb minor` | Minor key of Bb. |
| `B minor` | Minor key of B. |

#### `generate_audio_codes`

Type `BOOLEAN`. Range / default: true.

Run the ACE LLM that drafts audio codes.

**How it affects generation:** true = higher quality, slower. Off only if you pass a reference timbre (lab graphs do not). Podcast lanes keep it off on the instrumental beds and the ACE negative encoder - beds sit ducked under speech (test_podcast_ace_encoders_keep_instrumental_codes_off).

**This graph (all 15 instances):** `true`

#### `cfg_scale`

Type `FLOAT`. Range / default: 2.0.

Guidance inside audio-code generation.

**How it affects generation:** 2.0 is the ACE default. Higher follows tags/lyrics more tightly and can sound rigid.

**This graph (all 15 instances):** `2.0`

#### `temperature`

Type `FLOAT`. Range / default: 0.85.

Sampling temperature for audio codes.

**How it affects generation:** Lower = more deterministic. Higher = wilder fills.

**This graph (all 15 instances):** `0.85`

#### `top_p`

Type `FLOAT`. Range / default: 0.9.

Nucleus sampling.

**How it affects generation:** 0.9 is the lab default.

**This graph (all 15 instances):** `0.9`

#### `top_k`

Type `INT`. Range / default: 0 = off.

Top-k token cap.

**How it affects generation:** 0 disables top-k (lab).

**This graph (all 15 instances):** `0`

#### `min_p`

Type `FLOAT`. Range / default: 0.0.

Minimum probability floor.

**How it affects generation:** 0.0 disables min-p (lab).

**This graph (all 15 instances):** `0.0`

### `ConditioningZeroOut` - Conditioning Zero Out

Replace a conditioning with zeros (unconditional / empty negative).

!!! warning "Lab notes"

    ACE graphs zero the negative so CFG 1.0 stays a true uncond skip.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `conditioning` | in | `CONDITIONING` | Usually an unused negative encode. |
| `CONDITIONING` | out | `CONDITIONING` | Zeroed cond for KSampler.negative. |

No widgets. Sockets only.

### `KSampler` - KSampler

Denoise a latent for N steps at a CFG, sampler, and scheduler.

!!! warning "Lab notes"

    Distilled Klein is CFG 1.0 / 4 steps / euler / simple. Raising CFG is not a quality knob. Wan 5B uses uni_pc and CFG 5. LTX distilled uses euler / simple / CFG 1.0 / 20 steps. ACE-Step uses 8 steps / CFG 1.0 / euler. TRELLIS uses 12 steps / CFG 7.5 / euler / normal.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `model` | in | `MODEL` | UNET / transformer after any ModelSampling* patch. |
| `positive` | in | `CONDITIONING` | What to include (CLIP / ACE / LTX prompt). |
| `negative` | in | `CONDITIONING` | What to avoid. Distilled Klein ignores this well - put constraints in the positive. |
| `latent_image` | in | `LATENT` | Noise canvas or encoded start image / video / audio latent. |
| `LATENT` | out | `LATENT` | Denoised latent for VAE decode. |

#### `seed`

Type `INT`. Range / default: 0 ... 2^64-1; lab 42.

Random seed for the noise tensor.

**How it affects generation:** Same seed + same graph ~ same picture or clip. Lab locks 42 on smokes so drafts are comparable.

| Instance | Value |
| --- | --- |
| ACE sampler | `367` |
| ACE sampler | `373` |
| ACE sampler | `379` |
| ACE sampler | `383` |
| ACE sampler | `389` |
| ACE sampler | `397` |
| ACE sampler | `401` |
| ACE sampler | `409` |
| ACE sampler | `419` |
| ACE sampler | `421` |
| ACE sampler | `431` |
| ACE sampler | `433` |
| ACE sampler | `439` |
| ACE sampler | `443` |
| ACE sampler | `449` |
| Sampler | `42` |

#### `control_after_generate`

Type `COMBO`. Range / default: fixed (lab).

What happens to seed after Queue.

**How it affects generation:** fixed keeps iteration honest while you change the prompt.

**This graph (all 16 instances):** `fixed`

**Other choices**

| Choice | What it does |
| --- | --- |
| `fixed` | Keep this seed on the next Queue. Lab default for reproducible stills and 5 s prints. |
| `increment` | Add 1 after Queue. Use for a sequence of variations. |
| `decrement` | Subtract 1 after Queue. |
| `randomize` | Draw a new seed after Queue. Exploration only. |

#### `steps`

Type `INT`. Range / default: 1-10000; Klein distilled 4; LTX 20; Wan 20; ACE 8; TRELLIS 12.

Denoising iterations.

**How it affects generation:** More steps refine detail with diminishing returns. Distilled Klein is authored at 4 - raising steps is slower, not a quality knob. Do not raise LTX/Wan toward a 90 s denoise.

**This graph (all 16 instances):** `8`

#### `cfg`

Type `FLOAT`. Range / default: 0-100; Klein/LTX/ACE 1.0; Wan 5; TRELLIS 7.5.

Classifier-free guidance scale.

**How it affects generation:** Distilled Klein is CFG 1.0 - raising CFG is the wrong quality lever (use the Positive prompt, resolution, or still-hero). Wan silent 5B uses CFG 5. TRELLIS structure uses 7.5. At CFG 1.0 Comfy skips the negative pass.

**This graph (all 16 instances):** `1.0`

#### `sampler_name`

Type `COMBO`. Range / default: euler (most lab); uni_pc (Wan).

ODE / SDE algorithm that removes noise.

**How it affects generation:** euler is the lab still/AV/ACE default. uni_pc is the Wan 5B silent default. Ancestral/SDE samplers add extra randomness and weaken seed lock.

**This graph (all 16 instances):** `euler`

**Other choices**

| Choice | What it does |
| --- | --- |
| `euler` | First-order ODE. Lab default for Klein, LTX, ACE, and most stills. Fast and stable at CFG 1.0. |
| `euler_cfg_pp` | Euler with CFG++. Rarely needed on distilled Klein (CFG is already 1.0). |
| `euler_ancestral` | Adds ancestral noise each step. More variation; weaker exact seed lock. |
| `euler_ancestral_cfg_pp` | Ancestral Euler with CFG++. |
| `heun` | Second-order Heun. Slower, sometimes smoother; not a lab default. |
| `heunpp2` | Higher-order Heun variant. |
| `exp_heun_2_x0` | Exponential Heun (x0 prediction). |
| `exp_heun_2_x0_sde` | Exponential Heun SDE. Extra stochasticity. |
| `dpm_2` | DPM-Solver-2. Two function evals per step. |
| `dpm_2_ancestral` | Ancestral DPM-2. |
| `lms` | Linear multistep. Older; keep for experiments only. |
| `dpm_fast` | Fast DPM. Coarse, good for previews. |
| `dpm_adaptive` | Adaptive DPM. Step count is a hint, not a hard budget. |
| `dpmpp_2s_ancestral` | DPM++ 2S ancestral. Common SD1.5 pick; not a Klein default. |
| `dpmpp_2s_ancestral_cfg_pp` | DPM++ 2S ancestral with CFG++. |
| `dpmpp_sde` | DPM++ SDE. Stochastic, slower. |
| `dpmpp_sde_gpu` | DPM++ SDE on GPU noise. |
| `dpmpp_2m` | DPM++ 2M. Smooth; often used on SD-family, not distilled Klein. |
| `dpmpp_2m_cfg_pp` | DPM++ 2M with CFG++. |
| `dpmpp_2m_sde` | DPM++ 2M SDE. |
| `dpmpp_2m_sde_gpu` | DPM++ 2M SDE GPU noise. |
| `dpmpp_2m_sde_heun` | DPM++ 2M SDE Heun. |
| `dpmpp_2m_sde_heun_gpu` | DPM++ 2M SDE Heun GPU. |
| `dpmpp_3m_sde` | DPM++ 3M SDE. |
| `dpmpp_3m_sde_gpu` | DPM++ 3M SDE GPU. |
| `ddpm` | Classic DDPM. Slow; do not use on 121-frame LTX. |
| `lcm` | Latent Consistency. Needs an LCM-tuned model; not lab Klein/Wan/LTX. |
| `ipndm` | iPNDM multistep. |
| `ipndm_v` | iPNDM (v-prediction). |
| `deis` | DEIS multistep. |
| `cfgpp_ud10_ab` | CFG++ UD10 AB. Added in ComfyUI 0.35; not a lab default. |
| `res_multistep` | Res multistep. Some turbo recipes. |
| `res_multistep_cfg_pp` | Res multistep CFG++. |
| `res_multistep_ancestral` | Ancestral res multistep. |
| `res_multistep_ancestral_cfg_pp` | Ancestral res multistep CFG++. |
| `gradient_estimation` | Gradient-estimation sampler. |
| `gradient_estimation_cfg_pp` | Gradient-estimation CFG++. |
| `er_sde` | ER-SDE sampler. |
| `seeds_2` | SEEDS-2. |
| `seeds_3` | SEEDS-3. |
| `sa_solver` | SA-Solver. |
| `sa_solver_pece` | SA-Solver PECE. |
| `ddim` | DDIM. Deterministic; not a lab default. |
| `uni_pc` | UniPC. Lab Wan 5B silent graphs use this with CFG 5. |
| `uni_pc_bh2` | UniPC BH2 variant. |

#### `scheduler`

Type `COMBO`. Range / default: simple (most lab); normal (TRELLIS).

How sigmas are spaced across steps.

**How it affects generation:** simple is even spacing and matches distilled Klein / LTX / ACE. normal is the TRELLIS pair. Do not copy karras from an SD1.5 recipe onto Klein.

**This graph (all 16 instances):** `simple`

**Other choices**

| Choice | What it does |
| --- | --- |
| `simple` | Even sigma spacing. Lab default for Klein, Wan, LTX, and ACE. |
| `normal` | Linear timestep schedule. TRELLIS structure/texture stages use this. |
| `karras` | Karras sigmas. Often sharper on SD-family; not the lab default. |
| `exponential` | Exponential sigma decay. |
| `sgm_uniform` | SGM uniform. SD3-family default; Wan uses ModelSamplingSD3 shift instead. |
| `ddim_uniform` | Uniform DDIM schedule. |
| `beta` | Beta-distribution timesteps. |
| `linear_quadratic` | Linear then quadratic (Mochi-style). |
| `kl_optimal` | KL-optimal sigma curve. |

#### `denoise`

Type `FLOAT`. Range / default: 0-1; lab 1.0.

Fraction of the latent to replace with denoised signal.

**How it affects generation:** 1.0 is full generation (T2I / T2V / ACE). Values below 1 keep structure from an encoded start image (Klein edit / clay). Lab I2V uses dedicated latent nodes, not denoise<1 on empty noise.

**This graph (all 16 instances):** `1.0`

### `VAEDecodeAudio` - VAE Decode Audio

Decode an ACE audio latent to AUDIO.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `samples` | in | `LATENT` | ACE KSampler output. |
| `vae` | in | `VAE` | ACE VAE from the AIO checkpoint. |
| `AUDIO` | out | `AUDIO` | Waveform for SaveAudio. |

No widgets. Sockets only.

### `SaveAudio` - Save Audio

Write a FLAC/wav master.

!!! warning "Lab notes"

    Music graphs pair this with SaveAudioMP3 and EZAudioMetadata. Stem mix uses ez_stem_mix.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `audio` | in | `AUDIO` | Decoded ACE or mix. |

#### `filename_prefix`

Type `STRING`.

Save stem.

**How it affects generation:** Album tracks use NN - Song Title. Tags come from EZAudioMetadata.

| Instance | Value |
| --- | --- |
| FLAC master | `01 - Thirty Four Counts` |
| FLAC master | `02 - One Eighty Seven` |
| FLAC master | `03 - Eleven Seven Eighty` |
| FLAC master | `04 - Fake Electors` |
| FLAC master | `05 - Bathroom Boxes` |
| FLAC master | `06 - Statement of Worth` |
| FLAC master | `07 - University Tab` |
| FLAC master | `08 - Ukraine Hold` |
| FLAC master | `09 - Travel Memo` |
| FLAC master | `10 - Zero Tolerance` |
| FLAC master | `11 - Census Question` |
| FLAC master | `12 - Paris Walkout` |
| FLAC master | `13 - Emoluments Suite` |
| FLAC master | `14 - Seven Fifty` |
| FLAC master | `15 - Carroll Tab` |

### `SaveAudioMP3` - Save Audio (MP3)

Write an MP3 copy of the same take.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `audio` | in | `AUDIO` | Same AUDIO as SaveAudio. |

#### `filename_prefix`

Type `STRING`.

Save stem (match FLAC).

**How it affects generation:** Same NN - Song Title as the FLAC.

| Instance | Value |
| --- | --- |
| MP3 320k | `01 - Thirty Four Counts` |
| MP3 320k | `02 - One Eighty Seven` |
| MP3 320k | `03 - Eleven Seven Eighty` |
| MP3 320k | `04 - Fake Electors` |
| MP3 320k | `05 - Bathroom Boxes` |
| MP3 320k | `06 - Statement of Worth` |
| MP3 320k | `07 - University Tab` |
| MP3 320k | `08 - Ukraine Hold` |
| MP3 320k | `09 - Travel Memo` |
| MP3 320k | `10 - Zero Tolerance` |
| MP3 320k | `11 - Census Question` |
| MP3 320k | `12 - Paris Walkout` |
| MP3 320k | `13 - Emoluments Suite` |
| MP3 320k | `14 - Seven Fifty` |
| MP3 320k | `15 - Carroll Tab` |

#### `quality`

Type `COMBO`. Range / default: 320k.

Bitrate preset.

**How it affects generation:** 320k is the lab master. Lower bitrates are smaller and harsher on hats.

**This graph (all 15 instances):** `320k`

**Other choices**

| Choice | What it does |
| --- | --- |
| `320k` | Lab default. |
| `192k` | Smaller, more artifacts. |
| `128k` | Preview only. |

### `Note` - Note

On-canvas operator note (not executed).

!!! warning "Lab notes"

    Every lab graph has one. Purpose, models, sampler, occupancy, run steps.

#### `text`

Type `STRING`.

Markdown-ish operator note.

**How it affects generation:** Does not affect pixels. Read it before Queue.

| Instance | Value |
| --- | --- |
| Operator note | `## 01-thirty-four-counts US-safe rap **71 s diss** take: **thirty four counts**...` |
| Operator note | `## 02-one-eighty-seven US-safe rap **120 s diss** take: **one eighty seven**. F...` |
| Operator note | `## 03-eleven-seven-eighty US-safe rap **176 s diss** take: **eleven seven eight...` |
| Operator note | `## 04-fake-electors US-safe rap **80 s diss** take: **fake electors**. Fictiona...` |
| Operator note | `## 05-bathroom-boxes US-safe rap **131 s diss** take: **bathroom boxes**. Ficti...` |
| Operator note | `## 06-statement-of-worth US-safe rap **187 s diss** take: **statement of worth*...` |
| Operator note | `## 07-university-tab US-safe rap **89 s diss** take: **university tab**. Fictio...` |
| Operator note | `## 08-ukraine-hold US-safe rap **143 s diss** take: **ukraine hold**. Fictional...` |
| Operator note | `## 09-travel-memo US-safe rap **198 s diss** take: **travel memo**. Fictional M...` |
| Operator note | `## 10-zero-tolerance US-safe rap **100 s diss** take: **zero tolerance**. Ficti...` |
| Operator note | `## 11-census-question US-safe rap **156 s diss** take: **census question**. Fic...` |
| Operator note | `## 12-paris-walkout US-safe rap **208 s diss** take: **paris walkout**. Fiction...` |
| Operator note | `## 13-emoluments-suite US-safe rap **108 s diss** take: **emoluments suite**. F...` |
| Operator note | `## 14-seven-fifty US-safe rap **167 s diss** take: **seven fifty**. Fictional M...` |
| Operator note | `## 15-carroll-tab US-safe rap **210 s diss** take: **carroll tab**. Fictional M...` |
| Operator note | `## audio/albums/nill-bye/thirty-four-counts/album Album **Thirty Four Counts** ...` |
| Operator note | `## audio/albums/nill-bye/thirty-four-counts/cover Format / platform sets pixels...` |

### `LoadImage` - Load Image

Load a still from Comfy input/ (or upload).

!!! warning "Lab notes"

    I2V / edit graphs default example.png until you pick ez_still_*.png. App Mode shows Start image only when this node is wired.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `IMAGE` | out | `IMAGE` | RGB still. |
| `MASK` | out | `MASK` | Alpha if present. |

#### `image`

Type `STRING`.

Filename in input/.

**How it affects generation:** Point at the Klein still you just saved (ez_still_draft_*.png, ez_character_*.png, first.png).

**This graph (all 15 instances):** `cover.png`

#### `upload`

Type `COMBO`. Range / default: image.

Upload widget type.

**How it affects generation:** Leave image. This is the choose-file control, not a generation knob.

**This graph (all 15 instances):** `image`

### `EZAudioMetadata` - Audio Metadata

Stamp artist/album/title tags and optional cover on saved audio.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `audio` | in | `AUDIO` | Pass-through AUDIO. |
| `cover` | in | `IMAGE` | Optional. Unwired so App Queue does not require a file. |
| `audio` | out | `AUDIO` | Same AUDIO; files on disk get tags. |

#### `artist`

Type `STRING`.

ID3/Vorbis artist.

**How it affects generation:** Nill Bye vs Drive-through.

**This graph (all 15 instances):** `Nill Bye`

#### `album`

Type `STRING`.

Album title.

**How it affects generation:** Must match the folder album-slug display name.

**This graph (all 15 instances):** `Thirty Four Counts`

#### `title`

Type `STRING`.

Track title.

**How it affects generation:** Pairs with SaveAudio stem NN - Song Title.

| Instance | Value |
| --- | --- |
| Album metadata | `Thirty Four Counts` |
| Album metadata | `One Eighty Seven` |
| Album metadata | `Eleven Seven Eighty` |
| Album metadata | `Fake Electors` |
| Album metadata | `Bathroom Boxes` |
| Album metadata | `Statement of Worth` |
| Album metadata | `University Tab` |
| Album metadata | `Ukraine Hold` |
| Album metadata | `Travel Memo` |
| Album metadata | `Zero Tolerance` |
| Album metadata | `Census Question` |
| Album metadata | `Paris Walkout` |
| Album metadata | `Emoluments Suite` |
| Album metadata | `Seven Fifty` |
| Album metadata | `Carroll Tab` |

#### `track`

Type `INT`. Range / default: 1-99.

Track number.

**How it affects generation:** Numbered takes 01-20.

| Instance | Value |
| --- | --- |
| Album metadata | `1` |
| Album metadata | `2` |
| Album metadata | `3` |
| Album metadata | `4` |
| Album metadata | `5` |
| Album metadata | `6` |
| Album metadata | `7` |
| Album metadata | `8` |
| Album metadata | `9` |
| Album metadata | `10` |
| Album metadata | `11` |
| Album metadata | `12` |
| Album metadata | `13` |
| Album metadata | `14` |
| Album metadata | `15` |

#### `tracktotal`

Type `INT`.

Album track count.

**How it affects generation:** 15 or 20 depending on the album.

**This graph (all 15 instances):** `15`

#### `year`

Type `INT`. Range / default: 2026.

Tag year.

**How it affects generation:** Does not affect audio.

**This graph (all 15 instances):** `2026`

#### `art_mode`

Type `COMBO`. Range / default: skip.

Cover art policy.

**How it affects generation:** skip on every audio Queue (Cover LoadImage is bypassed). generate is klein occupancy - later session. upload: graph view, Ctrl+B Cover image, then wire.

**This graph (all 15 instances):** `skip`

**Other choices**

| Choice | What it does |
| --- | --- |
| `skip` | Lab default. No cover required. |
| `upload` | Un-bypass Cover image and wire the socket. |
| `generate` | Use cover.jpg from the album folder (klein session). |

#### `prefix`

Type `STRING`.

SaveAudio stem to stamp.

**How it affects generation:** Must match SaveAudio / SaveAudioMP3.

| Instance | Value |
| --- | --- |
| Album metadata | `01 - Thirty Four Counts` |
| Album metadata | `02 - One Eighty Seven` |
| Album metadata | `03 - Eleven Seven Eighty` |
| Album metadata | `04 - Fake Electors` |
| Album metadata | `05 - Bathroom Boxes` |
| Album metadata | `06 - Statement of Worth` |
| Album metadata | `07 - University Tab` |
| Album metadata | `08 - Ukraine Hold` |
| Album metadata | `09 - Travel Memo` |
| Album metadata | `10 - Zero Tolerance` |
| Album metadata | `11 - Census Question` |
| Album metadata | `12 - Paris Walkout` |
| Album metadata | `13 - Emoluments Suite` |
| Album metadata | `14 - Seven Fifty` |
| Album metadata | `15 - Carroll Tab` |

### `EZQuality` - Detail

Per-graph Detail ladder. Three named rungs (Draft / Standard / Final) plus Custom; JS writes family-specific sampler, UNET, CLIP, and VAE widgets, or refuses the apply.

!!! warning "Lab notes"

    Per-graph Detail ladder. presets.py is the only rung definition and the frontend reads a table generated from it. Every family that has a ladder offers the same three named rungs plus custom, and standard and custom both write nothing - standard means leaving the graph exactly as this App ships it, and custom means sending the widgets exactly as they are - so neither is ever refused. Draft and final are write-or-refuse: any write that cannot land (weight not in that loader's options, widget not built, a graph of another family, a banned weight) refuses the whole apply, the row keeps its previous rung, and the caption names every reason plus the host command that stages the missing file. Nothing is substituted for a weight that is not on disk, and the Python and JS paths refuse the same set. The caption is DERIVED from the live widgets, never from the rung name: <stack> - <steps> steps - CFG <cfg> - <license>, with the CFG term omitted on a family whose ladder has no CFG. When the widgets do not hold what the rung wrote the line is prefixed 'Edited: ' and each differing term says what the rung sets, and a graph no rung row describes reads as custom, which is what Queue sends in that state. At Queue the rung is re-applied only when the row moved since the last successful write, so a hand edit is never silently overwritten; a refused re-apply refuses Queue with the same caption. A rung never writes size (no EZImageFormat or width / height / format widget) and never writes a weight outside its own family, so Klein 9B and FLUX.2-dev are unreachable from a rung. A graph the ladder cannot write - no sampler and no loader to reach, or a family with no rungs (llm, none, Wan 14B) - carries no row at all, and a node whose mode is nonzero is ignored. Retired ids (lab, high, ultra, max, Free Commercial Use (<$10M), flux3-*, qwen-*) stay accepted input and normalize onto a rung; none is selectable. custom is selectable and normalizes onto itself. An explicit --quality that nothing recognizes is refused and named; an unrecognized value a graph recorded falls back to standard. Never --tier quality.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `quality` | out | `STRING` | Selected rung id. |

#### `quality`

Type `COMBO`. Range / default: standard.

Selected rung. The App row label mirrors the caption as Detail - <caption>, so the row states the steps, CFG, weights, and license Queue sends.

**How it affects generation:** Draft and final write steps, CFG where the family owns it, and the UNETLoader / CLIPLoader / VAELoader names on every sampler and loader instance the family reaches in the graph; standard writes nothing. Any write that cannot land refuses the apply whole rather than claiming a swap the prompt does not contain. A rung never touches the Width / Height or Duration widgets and never writes a weight outside its own family (Klein 9B and FLUX.2-dev are unreachable). On Klein, draft is the nvfp4 4B build at 4 steps / CFG 1.0 and final is the base 4B fp8 at 24 steps / CFG 3.5. Wan / LTX / film / audio / trellis move steps only, never CFG or weights, and the trellis ladder writes the three guided stages, leaving the unguided texture stage (CFG 1) on its authored steps. The opt-in FLUX 3 graphs (labs/opt-in/still-flux3-*) step 16 / 50 at CFG 1.0 / 3.5 across their INT8 and NVFP4 builds (gated pull: download-image --tier flux3 / flux3-base / flux3-nvfp4), and the opt-in Qwen graph (labs/opt-in/still-qwen-image) does the same across its turbo and base INT8 builds (download-image --tier qwen-image*); neither ladder reaches outside its own family.

**This graph (all 16 instances):** `standard`

**Other choices**

| Choice | What it does |
| --- | --- |
| `draft` | Quick look. Klein 4B nvfp4, 4 steps, CFG 1.0. Steps 12 on Wan / LTX / film, 4 on audio, 8 on the guided TRELLIS stages. |
| `standard` | What this App ships tuned for. Writes nothing, everywhere, so it always applies and is never refused. |
| `final` | Best this App's own stack can do. Klein 4B base fp8, 24 steps, CFG 3.5. Steps 32 on Wan / LTX / film, 24 on audio, 28 on the guided TRELLIS stages. |

### `EZModelCheck` - Check models

Manual disk check for occupancy + Detail weights. Queue does not run this node.

!!! warning "Lab notes"

    Click Check models (canvas button or App occupancy chip). Reports Ready, or missing files plus the host download command. Not an output node.

#### `status`

Type `STRING`.

Last check result.

**How it affects generation:** JS overwrites after Check models. Queue ignores this node.

**This graph (all 17 instances):** `Click Check models. Queue does not run this node.`

### `EZAlbumPack` - Album Pack

Write <Album>.m3u and <Album>.zip under albums/<Artist>/<Album>/.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `zip_path` | out | `STRING` | Zip path or empty on failure. |

#### `artist`

Type `STRING`.

Artist folder.

**How it affects generation:** Drive-through or Nill Bye.

**This graph:** `Nill Bye`

#### `album`

Type `STRING`.

Album folder display name.

**How it affects generation:** Queue tracks first (or album-render). CPU only.

**This graph:** `Thirty Four Counts`

### `UNETLoader` - Load Diffusion Model

Load a standalone transformer/UNET from diffusion_models/.

!!! warning "Lab notes"

    Lab files: flux-2-klein-4b-fp8.safetensors, wan2.2_ti2v_5B_fp16.safetensors, ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors. weight_dtype stays default.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `MODEL` | out | `MODEL` | Denoiser weights. |

#### `unet_name`

Type `STRING`.

Checkpoint filename under MODELS_DIR diffusion_models.

**How it affects generation:** Wrong family = Queue error or a melted picture. Lab pins Apache Klein 4B. Klein 9B / FLUX.2-dev are opt-in NC. MiniMax is banned.

**This graph:** `flux-2-klein-4b-fp8.safetensors`

#### `weight_dtype`

Type `COMBO`. Range / default: default.

Cast at load.

**How it affects generation:** default keeps the file's dtype (Klein FP8, LTX INT8-convrot, Wan FP16).

**This graph:** `default`

**Other choices**

| Choice | What it does |
| --- | --- |
| `default` | Load weights as stored. Lab UNETLoader always uses this. |
| `fp8_e4m3fn` | Cast to FP8 e4m3fn. Can save memory; may shift Klein/LTX quality. |
| `fp8_e4m3fn_fast` | FP8 e4m3fn with fast optimizations. |
| `fp8_e5m2` | Cast to FP8 e5m2. |

### `CLIPLoader` - Load CLIP

Load a text encoder. The type combo must match the UNET family.

!!! warning "Lab notes"

    Lab types: flux2 (Qwen3-4B), wan (UMT5), ltxv (Gemma4-with-proj). Wrong type is a Queue error, not a bad prompt. MiniMax type is banned.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `CLIP` | out | `CLIP` | Text encoder for CLIPTextEncode / ACE / LTX. |

#### `clip_name`

Type `STRING`.

Filename under text_encoders.

**How it affects generation:** Must match the family (qwen_3_4b, umt5_xxl, gemma4-12b-with-proj).

**This graph:** `qwen_3_4b.safetensors`

#### `type`

Type `COMBO`.

CLIPType enum. Picks tokenizer + template.

**How it affects generation:** flux2 wraps Klein strings in a Qwen chat template - do not paste <|im_start|>. wan is UMT5. ltxv is Gemma4-with-proj.

**This graph:** `flux2`

**Other choices**

| Choice | What it does |
| --- | --- |
| `flux2` | Klein 4B / Qwen3-4B text encoder. Lab stills. |
| `wan` | Wan 2.2 UMT5-XXL. Lab silent motion. |
| `ltxv` | LTX-2.5 Gemma4-with-proj. Lab AV. |
| `ace` | ACE-Step text encoder. Music graphs use CheckpointLoaderSimple instead. |
| `stable_diffusion` | SD1.x CLIP. Not a lab default. |
| `stable_cascade` | Stable Cascade CLIP. |
| `sd3` | SD3 CLIP stack. |
| `stable_audio` | Stable Audio T5. |
| `mochi` | Mochi T5. |
| `pixart` | PixArt. |
| `cosmos` | Cosmos T5. |
| `lumina2` | Lumina-2 Gemma. |
| `hidream` | HiDream. |
| `chroma` | Chroma. |
| `omnigen2` | OmniGen2. |
| `qwen_image` | Qwen-Image. |
| `hunyuan_image` | Hunyuan image. |
| `ovis` | Ovis. |
| `longcat_image` | LongCat image. Optional stub only. |
| `cogvideox` | CogVideoX T5. |
| `lens` | Lens. |
| `pixeldit` | PixelDit. |
| `ideogram4` | Ideogram. |
| `boogu` | Boogu. |
| `krea2` | Krea. |
| `joyimage` | JoyImage Qwen3-VL. |
| `mage` | Mage. |
| `minimax` | MiniMax. Banned in this studio (US Excluded Territory). Do not pick. |

#### `device`

Type `COMBO`. Range / default: default.

Where to load the encoder.

**How it affects generation:** default uses GPU. cpu is a debug escape hatch.

**This graph:** `default`

**Other choices**

| Choice | What it does |
| --- | --- |
| `default` | Load on the Comfy compute device (GPU). Lab default. |
| `cpu` | Force CPU. Much slower; only for debugging a CLIP load. |

### `VAELoader` - Load VAE

Load the autoencoder that maps pixels <-> latents (and LTX audio).

!!! warning "Lab notes"

    Do not mix families: flux2-vae, wan2.2_vae, ltx-2.5-video-vae-bf16, ltx-2.5-audio-vae-bf16.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `VAE` | out | `VAE` | Encoder/decoder. |

#### `vae_name`

Type `STRING`.

Filename under vae/.

**How it affects generation:** Wrong VAE = color trash or a shape error.

**This graph:** `flux2-vae.safetensors`

### `CLIPTextEncode` - CLIP Text Encode

Turn a prompt string into CONDITIONING for the sampler.

!!! warning "Lab notes"

    The dim CLIP box after Queue is this string. Prompt Enhance nodes rewrite it when Enhance is on.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `clip` | in | `CLIP` | Matching family encoder. |
| `text` | in | `STRING` | Often wired from Prompt Enhance so the widget is a preview. |
| `CONDITIONING` | out | `CONDITIONING` | Positive or negative cond. |

#### `text`

Type `STRING`.

Prompt encoded by CLIP.

**How it affects generation:** Klein: sentences, subject -> place -> light -> camera. Wan I2V: motion + one camera only. LTX: present-tense paragraph with audio interleaved. Distilled Klein quality lives here, not in CFG.

| Instance | Value |
| --- | --- |
| Positive | `square album cover, graphic print, ledger book, tally marks, marble courthouse ...` |
| Negative | `game-engine cutscene, Pixar rounded cartoon, illustration, muddy textures, melt...` |

### `EmptyFlux2LatentImage` - Empty Flux.2 Latent

Allocate a Klein / Flux.2 still latent (width x height x batch).

!!! warning "Lab notes"

    Draft 768x432 batch 2. Hero / LTX feeders 1280x704. Portrait 1024x1280 or 768x1280. 1280x720 is OK for thumbnails, not for LTX feeders.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `LATENT` | out | `LATENT` | Noise canvas for KSampler. |

#### `width`

Type `INT`. Range / default: lab 768 / 1280 / 1024 / 432....

Latent pixel width.

**How it affects generation:** Sets the still's width. Match the intended platform (16:9, 9:16, 1:1, 4:5).

**This graph:** `1024`

#### `height`

Type `INT`.

Latent pixel height.

**How it affects generation:** 1280x704 is the LTX VAE grid (div32). 1280x720 is not.

**This graph:** `1024`

#### `batch_size`

Type `INT`. Range / default: draft 2; others 1.

How many stills in one Queue.

**How it affects generation:** Draft uses 2 for a cheap fork. Heroes stay 1.

**This graph:** `1`

### `VAEDecode` - VAE Decode

Decode image/video latents to pixels.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `samples` | in | `LATENT` | KSampler output (video or still). |
| `vae` | in | `VAE` | Matching family VAE. |
| `IMAGE` | out | `IMAGE` | Frames or still. |

No widgets. Sockets only.

### `SaveImage` - Save Image

Write PNG stills under the output folder.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `images` | in | `IMAGE` | Decoded still or last-frame. |

#### `filename_prefix`

Type `STRING`.

Save prefix.

**How it affects generation:** Lab prefixes start with ez_. Last-frame savers on shot graphs feed concat-shots.

**This graph:** `albums/Nill Bye/Thirty Four Counts/cover`

### `EZKleinPromptEnhance` - Klein Prompt Enhance

Rewrite a lazy still/edit prompt for Klein 4B with on-box Qwen3-4B-Instruct.

!!! warning "Lab notes"

    Enhance on for lazy CLIP printers; off for authored recipes. Style ignored when it would fight an I2V start frame (not used here). Occupancy llm for the GGUF, then klein for the UNET.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `prompt` | in | `STRING` | Optional override of the widget (usually unwired). |
| `context` | in | `STRING` | Bible/research. Ignored when Enhance is off. |
| `image_desc` | in | `STRING` | Optional gated caption from EZImageDescribe. Unverified: the still, not the caption, is the authority on who and what i... |
| `background_cast` | in | `STRING` | Optional compact token from EZBackgroundCast. |
| `prompt` | out | `STRING` | String CLIP actually encodes. |

#### `sample`

Type `COMBO`. Range / default: custom.

Lab sample prompt or Custom.

**How it affects generation:** Custom keeps the textarea. Picking a sample fills and locks the Prompt. The App dropdown lists this graph's 30 recipes plus Custom (place recipes such as Cliff villa on photos/dream-house).

**This graph:** `square album cover, graphic print, ledger book, tally marks, marble courthouse steps, no faces, fictional act Nill Bye, album Thirty Four Counts, no text, no letters, no logos, no living person liken...`

```text
square album cover, graphic print, ledger book, tally marks, marble courthouse steps, no faces, fictional act Nill Bye, album Thirty Four Counts, no text, no letters, no logos, no living person likeness, no celebrity, no photograph
```

#### `prompt`

Type `STRING`.

Lazy sentence or authored still prompt.

**How it affects generation:** When Enhance is on, the GGUF expands this into Klein-native sentences.

**This graph:** `A photoreal still of a tropical coastal city rooftop terrace at golden hour. An original techno wizard in an unmarked dark indigo-violet suede running coat with silk-felt nap and faint circuit-thread...`

```text
A photoreal still of a tropical coastal city rooftop terrace at golden hour. An original techno wizard in an unmarked dark indigo-violet suede running coat with silk-felt nap and faint circuit-thread seams stands mid-stride on the terrace. Warm gold-cyan holographic glyph rings bloom from a compact unmarked data-staff, empty of lettering. Instagram 1:1 square. Subject centered, warm key, unmarked surfaces.
```

#### `enhance`

Type `BOOLEAN`. Range / default: on for lazy printers.

Run the rewriter.

**How it affects generation:** Off = encode the widget as-is (plus style suffix if set).

**This graph:** `true`

#### `mode`

Type `COMBO`. Range / default: t2i / edit / identity / text_swap / background_swap / background_edit.

System prompt flavor.

**How it affects generation:** t2i = new still. edit = change an existing still. identity = camera-free bible (identity-sheet). text_swap = glyph-lock lettering on a source still. background_swap = replace environment including ground. background_edit = restyle the environment in place.

**This graph:** `t2i`

**Other choices**

| Choice | What it does |
| --- | --- |
| `t2i` | New still. |
| `edit` | Klein-edit / clay / tweak. |
| `identity` | Camera-free identity bible. |
| `text_swap` | Replace lettering; source still owns look and size. |
| `background_swap` | Replace backdrop, ground, and nearby set dressing. |
| `background_edit` | Restyle or rewrite the environment; keep the subject. |

#### `duration_hint`

Type `STRING`.

Framing hint (YouTube 16:9 still, Instagram 4:5, ...).

**How it affects generation:** Steers aspect language in the rewrite. Does not set the latent size - EmptyFlux2LatentImage does.

**This graph:** `YouTube 16:9 still`

#### `style`

Type `COMBO`. Range / default: none.

Look reference woven into the CLIP prompt.

**How it affects generation:** none = off. Dropdown wins over style words already in the source. Hidden on I2V graphs.

**This graph:** `none`

**Other choices**

| Choice | What it does |
| --- | --- |
| `none` | Off. Do not weave a look reference into the CLIP prompt. |
| `photorealistic` | Photoreal photograph, natural materials, physically plausible light. |
| `cinematic_film_still` | Cinematic feature-film still, widescreen, motivated practicals. |
| `documentary_photography` | Observational documentary photograph, available light. |
| `analog_35mm_film` | Analog 35mm color-negative film grain and organic color. |
| `analog_120_medium_format` | Medium-format 120 film, creamy tones, fine grain. |
| `polaroid_instant` | Instant Polaroid print look, soft contrast, creamy highlights. |
| `golden_hour_photography` | Golden-hour photograph, warm sidelight, long shadows. |
| `overcast_natural_light` | Overcast natural light, soft sky-fill, open shadows. |
| `studio_product_photography` | Studio product photograph, seamless backdrop, soft key. |
| `editorial_fashion_photography` | Editorial fashion photograph, precise styling, magazine light. |
| `street_photography` | Candid street photograph, mixed city light, layered depth. |
| `architectural_photography` | Architectural photograph, corrected verticals, material texture. |
| `anime` | Japanese anime still, clean cel color, sharp line. |
| `manga_screentone` | Black-and-white manga ink and screentone. |
| `cartoon` | Bold cartoon illustration, thick outline, flat color. |
| `western_comic_book` | Western comic-book inks, Ben-Day dots, saturated print color. |
| `saturday_morning_cartoon` | Saturday-morning cartoon cel, limited palette, painted background. |
| `storybook_illustration` | Storybook illustration, soft paint, narrative composition. |
| `watercolor_illustration` | Transparent watercolor on paper, wet-into-wet blooms. |
| `gouache_illustration` | Opaque gouache painting, matte pigment, graphic shapes. |
| `ink_and_wash` | Ink-and-wash drawing, black ink and grey washes. |
| `colored_pencil` | Colored-pencil drawing, layered strokes, paper grain. |
| `charcoal_sketch` | Charcoal sketch, vine blacks and kneaded-eraser lights. |
| `line_art` | Clean black line art, minimal fill. |
| `cel_shaded` | Cel-shaded illustration, hard shadow bands, graphic highlights. |
| `risograph_print` | Risograph print, limited spot inks, grainy stipple. |
| `3d_feature_animation` | 3D feature-animation still, rounded forms, physically based materials. |
| `pixar_like_3d` | Stylized feature 3D, appealing proportions, soft GI. |
| `claymation` | Claymation still, fingerprint clay, miniature set. |
| `stop_motion` | Stop-motion puppet still, practical miniature set. |
| `unreal_engine_cinematic` | Real-time cinematic 3D, sharp materials, cinematic camera. |
| `isometric_3d` | Isometric 3D diorama, even light, readable volumes. |
| `low_poly` | Low-poly 3D, faceted geometry, flat vertex color. |
| `voxel` | Voxel art, cubic voxels, limited palette. |
| `oil_painting` | Oil painting on canvas, visible brushwork, rich impasto. |
| `impressionist_painting` | Impressionist oil, broken color, outdoor light. |
| `cubist` | Cubist painting, faceted planes, simultaneous viewpoints. |
| `art_nouveau` | Art Nouveau illustration, whiplash curves, botanical ornament. |
| `ukiyo_e_woodblock` | Ukiyo-e woodblock print, mineral pigments, keyblock line. |
| `baroque_oil` | Baroque oil, dramatic chiaroscuro, theatrical spotlight. |
| `digital_matte_painting` | Digital matte painting, epic environment, atmospheric perspective. |
| `concept_art` | Production concept art, readable design, cinematic key light. |
| `cyberpunk` | Cyberpunk night, wet asphalt, neon magenta and cyan. |
| `solarpunk` | Solarpunk day, greenery on architecture, warm sun. |
| `film_noir` | Film-noir still, high-contrast black and white, hard key. |
| `1970s_grain` | 1970s film still, warm print, heavy grain. |
| `vaporwave` | Vaporwave still, pastel neon, chrome, VHS softness. |
| `pixel_art` | Pixel art, limited palette, visible pixels, cluster shading. |
| `papercraft` | Papercraft diorama, cut paper layers, studio light. |
| `blueprint_technical_drawing` | Blueprint technical drawing, white line on cyan ground. |
| `black_and_white_photography` | Black-and-white still photograph, silver-gelatin tonal scale. |
| `infrared_false_color` | False-color infrared still, pale foliage, dark sky. |
| `long_exposure_night` | Long-exposure night photograph, light trails, frozen ambient glow. |
| `underwater_photography` | Submerged still through water, cyan-green falloff, caustic rays. |
| `aerial_oblique` | Oblique aerial still from high altitude, wide ground coverage. |
| `tilt_shift_miniature` | Tilt-shift still, miniaturized real scene, razor plane of focus. |
| `double_exposure_film` | Double-exposure analog still, two scenes overlaid in one frame. |
| `wet_plate_collodion` | Wet-plate collodion still, silvered highlights, uneven edges. |
| `cyanotype_print` | Cyanotype print, Prussian-blue iron process on paper. |
| `platinum_print` | Platinum-palladium contact print, matte noble-metal tones. |
| `daguerreotype` | Daguerreotype plate, mirrored silver, razor-thin focal plane. |
| `tintype` | Tintype ferrotype on dark lacquered metal. |
| `pinhole_camera` | Pinhole-camera still, infinite depth, soft vignetting. |
| `large_format_view_camera` | Large-format view-camera still, extreme resolving power. |
| `macro_photography` | Macro still at life-size or greater, shallow plane on a tiny subject. |
| `astrophotography` | Astrophotograph of night sky, tracked stars, deep black sky. |
| `high_key_studio_portrait` | High-key studio sitter still, bright seamless, open shadows. |
| `low_key_studio_portrait` | Low-key studio sitter still, face emerging from deep black. |
| `newspaper_halftone` | Newspaper halftone photograph, coarse ink dots on newsprint. |
| `cctv_security_still` | Security-camera still, wide-angle compression, surveillance color. |
| `pastel_drawing` | Soft-pastel drawing on toned paper, chalk dust. |
| `oil_pastel` | Oil-pastel drawing, waxy dense sticks on paper. |
| `marker_illustration` | Alcohol-marker illustration, streaked fills on layout paper. |
| `ballpoint_pen` | Ballpoint-pen drawing on notebook paper, hatching density. |
| `crosshatch_pen_ink` | Crosshatched dip-pen and ink drawing on Bristol. |
| `linocut_print` | Linocut relief print, carved gouge marks on paper. |
| `woodcut_print` | Northern woodcut relief print, carved plank grain. |
| `etching_intaglio` | Copper-plate etching, bitten line and plate tone. |
| `stipple_illustration` | Stipple illustration built from ink dots only. |
| `graffiti_mural` | Spray-paint graffiti mural on brick or concrete. |
| `botanical_illustration` | Scientific botanical illustration on white vellum. |
| `medical_illustration` | Didactic medical illustration, cutaways, clean anatomy. |
| `fashion_croquis` | Fashion croquis, elongated figure, garment flats. |
| `retro_travel_poster` | Mid-century travel poster, flat lithograph color. |
| `pop_art_screenprint` | Pop-art screenprint, hard color flats, commercial-print dots. |
| `manhwa_webtoon` | Full-color Korean webtoon still, soft painterly cells. |
| `gongbi_meticulous` | Gongbi meticulous painting, fine-outline mineral color on silk. |
| `illuminated_manuscript` | Medieval illuminated-manuscript miniature on vellum, gold leaf. |
| `silhouette_cutout` | Black paper-cut silhouette on a pale field. |
| `cloisonne_enamel` | Cloisonné enamel, metal cloisons holding vitreous color. |
| `stained_glass` | Stained-glass window, lead cames, pot-metal color. |
| `mosaic_tile` | Secular tesserae mosaic of stone and glass tiles. |
| `pointillism` | Pointillist painting, discrete dots of pure pigment. |
| `fauvism` | Fauvist painting, violent unmixed color, wild brush. |
| `surrealism` | Surrealist painting, dream logic, precise impossible objects. |
| `expressionism` | Expressionist painting, distorted form, emotional color. |
| `abstract_expressionism` | Abstract-expressionist canvas, gestural drips, stained fields. |
| `rococo` | Rococo painting, pastel silk, ornamental lightness. |
| `neoclassical_oil` | Neoclassical oil, marble-smooth figures, civic clarity. |
| `romantic_landscape` | Romantic landscape oil, sublime weather, tiny figures. |
| `dutch_golden_age` | Dutch Golden Age oil, north-window light, quiet interior. |
| `fresco_buon` | Buon fresco on wet plaster, mineral pigment locked in lime. |
| `tempera_panel` | Egg-tempera on gessoed panel, fine hatch, matte finish. |
| `byzantine_mosaic_icon` | Byzantine gold-ground mosaic icon, frontal sacred geometry. |
| `art_deco` | Art Deco illustration, sunburst geometry, chrome and lacquer. |
| `constructivist_poster` | Constructivist poster, diagonal photomontage, block geometry. |
| `naive_folk_painting` | Naive folk painting, flat perspective, patterned interiors. |
| `encaustic_wax` | Encaustic painting, fused beeswax and pigment. |
| `photoreal_oil_painting` | Photoreal oil painting on canvas, brush and weave, not a camera capture. |
| `pre_raphaelite` | Pre-Raphaelite oil, jewel color, botanical minuteness. |
| `symbolism` | Symbolist painting, mythic hush, jeweled dusk. |
| `bauhaus_graphic` | Bauhaus graphic, primary geometry, spare workshop color. |
| `toon_shaded_3d` | Toon-shaded 3D, inked volume outlines on modeled forms. |
| `early_cgi_scanline` | Early-1990s scanline CGI, plastic shaders, visible aliasing. |
| `miniature_tabletop` | Painted tabletop wargame miniature on hobby basing. |
| `interlocking_brick` | Interlocking-brick diorama, studded plastic bricks. |
| `plush_toy` | Plush-toy still, stitched felt and pile fabric. |
| `felt_craft` | Needle-felted wool sculpture, fuzzy fibers standing off the form. |
| `origami` | Folded origami paper, visible crease pattern holding the form. |
| `sand_animation` | Sand-on-glass animation still, grains pushed into form. |
| `cutout_animation` | Hinged cutout-animation still, paper puppets on a painted board. |
| `rotoscope` | Rotoscoped still, traced live-action with graphic paint-over. |
| `porcelain_figurine` | Glazed porcelain figurine, kiln shine, collectible scale. |
| `wood_carving` | Carved wood sculpture, chisel facets and open grain. |
| `blown_glass` | Blown-glass sculpture, transparent color, furnace stretch. |
| `ice_sculpture` | Carved ice sculpture, internal fractures, cold speculars. |
| `neon_tube` | Bent neon-tube sculpture, glowing gas in glass. |
| `painted_resin_miniature` | Hand-painted display resin figure, garage-kit scale. |
| `inflatable_sculpture` | Inflatable vinyl sculpture, seams and gloss holding air. |
| `paper_theater_2_5d` | 2.5D paper theater, layered flats with shallow parallax. |
| `steampunk` | Brass-and-steam Victorian machine-age still. |
| `dieselpunk` | Interwar dieselpunk still, riveted steel, wartime chrome. |
| `cottagecore` | Cottagecore still, linen, wildflowers, hearth warmth. |
| `dark_academia` | Dark-academia still, oak libraries, wool, lamplight. |
| `synthwave` | Synthwave still, hot magenta-orange sunset grid. |
| `gothic_horror` | Gothic-horror still, candlelit stone, deep umber dread. |
| `high_fantasy` | High-fantasy painterly still, mythic armor, enchanted dusk. |
| `western_dust` | Dust-bowl western still, hard sun on adobe and sage. |
| `retrofuturism_1950s` | 1950s retrofuturist still, atomic-age chrome and aqua. |
| `brutalist` | Brutalist concrete still, board-formed mass, overcast civic light. |
| `memphis_design` | Memphis-Milano still, squiggle laminates, candy geometry. |
| `y2k_gloss` | Y2K gloss still, iridescent plastics, icy chrome orbs. |
| `vhs_tracking` | VHS tracking-error still, warped scanlines, chroma smear. |
| `crt_scanlines` | CRT monitor still, RGB phosphor, visible scanlines. |
| `glitch_art` | Datamosh glitch still, blocky codec tears across the frame. |
| `holographic` | Holographic-foil still, rainbow diffraction on chrome. |
| `bioluminescent` | Bioluminescent night still, living glow in deep-blue dark. |
| `post_apocalyptic` | Post-apocalyptic still, rust, dust, broken concrete, sickly sun. |
| `afrofuturism` | Afrofuturist still, diasporic ornament, cosmic metals, sunlit future. |
| `psychedelic_1960s` | 1960s psychedelic still, molten contour, vibrating complementary color. |
| `webtoon_color_hold` | Webtoon color hold, hard flats. |
| `ova_paint_nineties` | 1990s OVA paint, acetate cel. |
| `late_night_cel_city` | Late-night cel city, neon planes. |
| `watercolor_layout_bg` | Watercolor layout background, paper tooth. |
| `thick_ink_action_still` | Thick-ink action still, speedlines. |
| `soft_pastel_romance_still` | Soft pastel romance still, airbrush blush. |
| `analog_acetate_cel` | Analog acetate cel, pegbar. |
| `digital_paint_anime_still` | Digital-paint anime still, soft blends. |
| `limited_tv_color_hold` | Limited TV color hold, small palette. |
| `sparkle_highlight_anime` | Sparkle-highlight anime, catchlights. |
| `heavy_screentone_color` | Heavy screentone color, tone sheets. |
| `school_rooftop_cel` | School-rooftop cel, chain-link sky. |
| `train_window_anime_bg` | Train-window anime background, BG streaks. |
| `festival_lantern_cel` | Festival-lantern cel, paper glow. |
| `rain_reflection_anime` | Rain-reflection anime, wet cel. |
| `winter_breath_cel` | Winter-breath cel, vapor clouds. |
| `summer_heat_cel` | Summer-heat cel, heat haze. |
| `mecha_cockpit_cel` | Mecha-cockpit cel, instrument glow. |
| `magic_circle_cel` | Magic-circle cel, glyph glow. |
| `food_steam_anime` | Food-steam anime, steam curls. |
| `sports_speedline_cel` | Sports-speedline cel, radial lines. |
| `horror_shadow_cel` | Horror-shadow cel, graphic bands. |
| `slice_of_life_flat` | Slice-of-life flat cel, household props. |
| `historical_ink_anime` | Historical ink anime, ink-wash architecture. |
| `stage_spotlight_cel` | Stage-spotlight cel, cone key. |
| `beach_sparkle_cel` | Beach-sparkle cel, water glitter. |
| `shrine_steps_cel` | Shrine-steps cel, dawn mist. |
| `subway_rush_cel` | Subway-rush cel, packed car. |
| `library_dust_cel` | Library-dust cel, sunshaft motes. |
| `rooftop_laundry_cel` | Rooftop-laundry cel, sheet lines. |
| `convenience_night_cel` | Convenience-night cel, interior glow. |
| `petal_fall_cel` | Petal-fall cel, blossom ticks. |
| `maple_path_cel` | Maple-path cel, fallen leaves. |
| `snow_footprint_cel` | Snow-footprint cel, trail of prints. |
| `cat_alley_cel` | Cat-alley cel, watching cat. |
| `bicycle_slope_cel` | Bicycle-slope cel, sky rim. |
| `river_firefly_cel` | River-firefly cel, firefly ticks. |
| `clock_tower_cel` | Clock-tower cel, unmarked face. |
| `greenhouse_cel_still` | Greenhouse cel still, glass dapples. |
| `bakery_dawn_cel` | Bakery-dawn cel, oven glow. |
| `radio_booth_cel` | Radio-booth cel, foam wedges. |
| `observatory_cel_still` | Observatory cel still, dome and stars. |
| `fishing_pier_cel` | Fishing-pier cel, wet planks. |
| `desert_bus_cel` | Desert-bus cel, heat haze. |
| `island_ferry_cel` | Island-ferry cel, wake water. |
| `attic_window_cel` | Attic-window cel, dust shaft. |
| `rooftop_pool_cel` | Rooftop-pool cel, water caustics. |
| `night_market_cel` | Night-market cel, stall glow. |
| `dawn_switchback_cel` | Dawn-switchback cel, raking dawn. |
| `clockwork_festival_cel` | Clockwork-festival cel, decorative gears. |
| `rubber_hose_ink` | Rubber-hose ink, looping limbs. |
| `sunday_funnies_halftone` | Sunday-funnies halftone, newsprint primaries. |
| `editorial_gag_panel` | Editorial gag panel, brush contour. |
| `limited_tv_paint` | Limited TV paint, tiny paint set. |
| `crayon_saturday_still` | Crayon Saturday still, wax stroke. |
| `marker_comp_toon` | Marker-comp toon, felt-tip bleed. |
| `flat_shape_toon` | Flat-shape toon, simple geometry. |
| `clay_outline_toon` | Clay-outline toon, rounded contour. |
| `newsprint_comic_color` | Newsprint comic color, off-register primaries. |
| `brush_pen_toon` | Brush-pen toon, dry-brush contour. |
| `chalkboard_toon` | Chalkboard toon, chalk dust. |
| `felt_board_toon` | Felt-board toon, cut-cloth shapes. |
| `sticker_sheet_toon` | Sticker-sheet toon, die-cut gloss. |
| `balloon_animal_toon` | Balloon-animal toon, inflated gloss. |
| `woodcut_toon` | Woodcut toon, gouge marks. |
| `linocut_toon` | Linocut toon, rolled-ink flats. |
| `collage_cutout_toon` | Collage-cutout toon, scissor edges. |
| `puppet_show_toon` | Puppet-show toon, cloth and rods. |
| `matchstick_toon` | Matchstick toon, stick limbs. |
| `doodle_margin_toon` | Doodle-margin toon, ruled paper. |
| `cereal_box_toon` | Cereal-box toon, loud pack art. |
| `birthday_card_toon` | Birthday-card toon, foil balloons. |
| `sidewalk_chalk_toon` | Sidewalk-chalk toon, pavement tooth. |
| `window_paint_toon` | Window-paint toon, tempera on glass. |
| `yarn_outline_toon` | Yarn-outline toon, stitched contour. |
| `button_eye_toon` | Button-eye toon, felt and buttons. |
| `paper_bag_toon` | Paper-bag toon, kraft crayon. |
| `sock_puppet_toon` | Sock-puppet toon, googly craft eyes. |
| `party_banner_toon` | Party-banner toon, bunting shapes. |
| `ice_cream_toon` | Ice-cream toon, drip scoops. |
| `circus_poster_toon` | Circus-poster toon, big-top shapes. |
| `toy_block_toon` | Toy-block toon, wooden cubes. |
| `marble_run_toon` | Marble-run toon, glass orbs. |
| `kaleidoscope_toon` | Kaleidoscope toon, mirrored shards. |
| `snow_globe_toon` | Snow-globe toon, glitter in glass. |
| `cookie_cutter_toon` | Cookie-cutter toon, cut dough. |
| `shadow_puppet_toon` | Shadow-puppet toon, backlit silhouettes. |
| `flipbook_toon` | Flipbook toon, page corners. |
| `stencil_spray_toon` | Stencil-spray toon, crisp masks. |
| `gag_balloon_toon` | Gag-balloon toon, empty speech shapes. |
| `pie_gag_toon` | Pie-gag toon, flying cream. |
| `anvil_gag_toon` | Anvil-gag toon, scale gag. |
| `spring_shoes_toon` | Spring-shoes toon, coiled bounce. |
| `cannon_gag_toon` | Cannon-gag toon, smoke puffs. |
| `trampoline_toon` | Trampoline toon, stretch bounce. |
| `whoopee_cushion_toon` | Whoopee-cushion toon, rubber disc. |
| `banana_peel_toon` | Banana-peel toon, slip setup. |
| `magnet_gag_toon` | Magnet-gag toon, flying metal. |
| `invisible_ink_toon` | Invisible-ink toon, UV glow doodle. |
| `jack_in_box_toon` | Jack-in-box toon, sprung lid. |
| `stop_motion_felt` | Stop-motion felt, felt nap. |
| `paper_cutout_two_five` | Paper cutout 2.5D, stacked card planes. |
| `paint_on_glass` | Paint-on-glass, wet pigment smears. |
| `toon_shaded_cgi` | Toon-shaded CGI, banded shadow. |
| `claymation_armature` | Claymation armature, thumbprints. |
| `sand_animation_still` | Sand animation still, poured grains. |
| `pinboard_animation` | Pinboard animation, raised pins. |
| `hinged_silhouette_sheet` | Hinged silhouette sheet, hinged black figures. |
| `pixilation_live` | Pixilation live, stepped pose. |
| `rotoscope_paint` | Rotoscope paint, traced contour. |
| `replacement_animation` | Replacement animation, swapped mouth card. |
| `cutout_multiplane` | Cutout multiplane, glass layers. |
| `object_animation_still` | Object animation still, posed household items. |
| `stratacut_clay` | Stratacut clay, sliced color loaf. |
| `time_lapse_animation` | Time-lapse animation still, stepped daylight. |
| `go_motion_still` | Go-motion still, smear tails. |
| `clay_morph_still` | Clay-morph still, mid-reshape. |
| `wire_puppet_still` | Wire-puppet still, visible armature. |
| `foam_latex_puppet` | Foam-latex puppet, painted foam skin. |
| `ball_and_socket_puppet` | Ball-and-socket puppet, machined joints. |
| `pixel_stop_motion` | Pixel stop-motion, physical beads. |
| `lego_brick_still` | Brick-built animation still, interlocking studs. |
| `wool_needle_felt` | Wool needle-felt, stab texture. |
| `origami_animation` | Origami animation still, fold creases. |
| `kirigami_still` | Kirigami still, cut-and-fold architecture. |
| `zoetrope_still` | Zoetrope still, sequential strip. |
| `phenakistoscope_still` | Phenakistoscope still, radial sequence. |
| `thaumatrope_still` | Thaumatrope still, two-sided hold. |
| `flipbook_stack_3d` | Flipbook stack 3D, page thickness. |
| `cymatics_animation` | Cymatics animation still, standing-wave powder. |
| `ferrofluid_still` | Ferrofluid still, spiked magnetic liquid. |
| `ink_in_water_still` | Ink-in-water still, blooming plumes. |
| `oil_on_water_still` | Oil-on-water still, swirling film. |
| `smoke_tank_still` | Smoke-tank still, volume wisps. |
| `sparkler_trails_still` | Sparkler-trails still, held light paths. |
| `light_painting_anim` | Light-painting animation still, drawn light path. |
| `diorama_tilt_band` | Diorama tilt-band still, diorama world. |
| `forced_perspective_set` | Forced-perspective set still, giant prop. |
| `rear_projection_still` | Rear-projection still, screen world. |
| `front_projection_still` | Front-projection still, reflected plate. |
| `motion_control_miniature` | Motion-control miniature still, repeatable rig. |
| `animatronic_still` | Animatronic still, mechanical brows. |
| `suitmation_still` | Suitmation still, built creature suit. |
| `prosthetic_creature_still` | Prosthetic creature still, foam appliances. |
| `stop_frame_city` | Stop-frame city still, block metropolis. |
| `garden_stop_motion` | Garden stop-motion still, posed plants. |
| `kitchen_stop_motion` | Kitchen stop-motion still, walking utensils. |
| `office_stop_motion` | Office stop-motion still, marching stationery. |
| `workshop_stop_motion` | Workshop stop-motion still, posed tools. |
| `harbor_stop_motion` | Harbor stop-motion still, tactile toy quay. |

#### `catalog`

Type `STRING`.

Sample-catalog id (graph stem).

**How it affects generation:** Internal. Leave as stamped so sample dropdowns resolve.

**This graph:** `audio/albums/nill-bye/thirty-four-counts/cover`

### `EZNegativePromptEnhance` - Negative Prompt Enhance

Rewrite a negative CLIP seed against the final positive, keeping out what the goal cannot survive. Stays on when Rewrite prompt is off.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `positive` | in | `STRING` | Final positive CLIP string (enhance output, Prompt Join, or shot bundle). |
| `prompt` | out | `STRING` | Negative string. |

#### `prompt`

Type `STRING`.

Negative seed (artifacts, not style).

**How it affects generation:** FLUX-family models do not use negatives well. Keep this short; put constraints in the positive.

**This graph:** `game-engine cutscene, Pixar rounded cartoon, illustration, muddy textures, melted geometry, duplicate limbs, watermarks, oversharpen halos, muddy blacks`

```text
game-engine cutscene, Pixar rounded cartoon, illustration, muddy textures, melted geometry, duplicate limbs, watermarks, oversharpen halos, muddy blacks
```

#### `enhance`

Type `BOOLEAN`.

Rewrite negative. App label: Rewrite negative.

**How it affects generation:** Stays on when Rewrite prompt is off. Off skips the LLM; the conflict filter still runs.

**This graph:** `true`

#### `family`

Type `COMBO`.

Which negative family.

**How it affects generation:** Must match the UNET on the canvas.

**This graph:** `klein`

**Other choices**

| Choice | What it does |
| --- | --- |
| `klein` | Klein stills. |
| `wan` | Wan silent. |
| `ltx` | LTX AV. |
| `zimage` | Z-Image Turbo (CFG 1; list is documentation). |
| `longcat` | LongCat-Video. |
| `dreamx` | DreamX-Creator AV. |
| `s2v` | Wan S2V; wav owns speech. |

#### `goal`

Type `COMBO`.

What the shot is for, so the rewrite keeps out what that deliverable cannot survive.

**How it affects generation:** auto derives one from the stamped lane; none refuses the lane. Appended between the family prompt and the Cinema Rack addendum.

**This graph:** `audio/albums/nill-bye/thirty-four-counts/cover`

### `EZImageFormat` - Format / platform

Pick a Klein still canvas (aspect or named platform) and an optional Cinema Rack look recipe.

!!! warning "Lab notes"

    photos/still-studio wires width/height/batch into EmptyFlux2LatentImage, hint into Enhance duration_hint, prefix into SaveImage, and look splice into Enhance context. Detail does not change size. Match input snaps aspect to a loaded still.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `image` | in | `IMAGE` | Optional still used when Output size is Match input. |
| `width` | out | `INT` | Latent width (div16). |
| `height` | out | `INT` | Latent height (div16). |
| `batch` | out | `INT` | Batch size. |
| `hint` | out | `STRING` | Enhance duration / framing line. |
| `prefix` | out | `STRING` | SaveImage filename prefix. |
| `context` | out | `STRING` | Look-recipe splice for Enhance context. |

#### `format`

Type `COMBO`. Range / default: 16:9 LTX feeder / platform jobs / Custom.

Aspect or named platform job.

**How it affects generation:** Preset writes pixels, save prefix, and Rewrite prompt framing. Custom uses Width x Height (snapped to div16, max 2048). Does not change the Detail rung, CLIP, or VAE.

**This graph:** `Instagram - square (1024x1024)`

**Other choices**

| Choice | What it does |
| --- | --- |
| `Custom` | Width x Height widgets, snapped to div16. |
| `16:9 draft (768x432)` | 768x432. aspect_16_9_draft. |
| `16:9 LTX feeder (1280x704)` | 1280x704. aspect_16_9_ltx. |
| `16:9 (1280x720)` | 1280x720. aspect_16_9. |
| `16:9 mid (1024x576)` | 1024x576. aspect_16_9_mid. |
| `1:1 square (1024x1024)` | 1024x1024. aspect_1_1. |
| `1:1 circle-safe (768x768)` | 768x768. aspect_1_1_circle. |
| `4:5 portrait (1024x1280)` | 1024x1280. aspect_4_5. |
| `9:16 draft (432x768)` | 432x768. aspect_9_16_draft. |
| `9:16 (576x1024)` | 576x1024. aspect_9_16. |
| `9:16 LTX feeder (768x1280)` | 768x1280. aspect_9_16_ltx. |
| `~1.91:1 landscape (1216x640)` | 1216x640. aspect_191. |
| `~3:1 banner (1536x512)` | 1536x512. aspect_3_1. |
| `4:1 banner (1536x384)` | 1536x384. aspect_4_1. |
| `2:3 pin (768x1152)` | 768x1152. aspect_2_3. |
| `3:4 panel (768x1024)` | 768x1024. aspect_3_4. |
| `YouTube - thumbnail (1280x720)` | 1280x720. youtube_thumb. |
| `YouTube - channel art (1536x864)` | 1536x864. youtube_channel_art. |
| `YouTube - channel icon (768x768)` | 768x768. youtube_channel_icon. |
| `YouTube - Shorts thumb (576x1024)` | 576x1024. youtube_shorts_thumb. |
| `YouTube - Community (1024x1024)` | 1024x1024. youtube_community. |
| `YouTube - chapter card (1280x720)` | 1280x720. youtube_chapter. |
| `YouTube - subscribe plate (1280x720)` | 1280x720. youtube_subscribe. |
| `YouTube - end screen (1280x720)` | 1280x720. youtube_endscreen. |
| `Instagram - square (1024x1024)` | 1024x1024. ig_square. |
| `Instagram - 4:5 portrait (1024x1280)` | 1024x1280. ig_portrait. |
| `Instagram - landscape (1216x640)` | 1216x640. ig_landscape. |
| `Instagram - Story (576x1024)` | 576x1024. ig_story. |
| `Instagram - Reel cover (576x1024)` | 576x1024. ig_reel. |
| `Instagram - Highlight (768x768)` | 768x768. ig_highlight. |
| `Instagram - profile (768x768)` | 768x768. ig_profile. |
| `TikTok - cover (576x1024)` | 576x1024. tt_cover. |
| `TikTok - Shop (1024x1024)` | 1024x1024. tt_shop. |
| `X - post (1280x720)` | 1280x720. x_post. |
| `X - header (1536x512)` | 1536x512. x_header. |
| `X - card (1216x640)` | 1216x640. x_card. |
| `LinkedIn - square (1024x1024)` | 1024x1024. li_post. |
| `LinkedIn - landscape (1216x640)` | 1216x640. li_landscape. |
| `LinkedIn - banner (1536x384)` | 1536x384. li_banner. |
| `LinkedIn - article (1216x640)` | 1216x640. li_article. |
| `Pinterest - pin (768x1152)` | 768x1152. pin. |
| `Pinterest - Idea Pin (576x1024)` | 576x1024. pin_story. |
| `Facebook - post (1216x640)` | 1216x640. fb_post. |
| `Threads - 4:5 (1024x1280)` | 1024x1280. threads. |
| `Twitch - offline (1280x720)` | 1280x720. twitch_offline. |
| `Twitch - starting soon (1280x720)` | 1280x720. twitch_starting. |
| `Twitch - BRB (1280x720)` | 1280x720. twitch_brb. |
| `Twitch - ending (1280x720)` | 1280x720. twitch_ending. |
| `Twitch - overlay (1280x720)` | 1280x720. twitch_overlay. |
| `Twitch - panel (768x1024)` | 768x1024. twitch_panel. |
| `Twitch - profile (768x768)` | 768x768. twitch_profile. |
| `Twitch - banner (1536x512)` | 1536x512. twitch_banner. |
| `Spotify - playlist (1024x1024)` | 1024x1024. spot_playlist. |
| `Spotify - Canvas still (576x1024)` | 576x1024. spot_canvas. |
| `Album - cover (1024x1024)` | 1024x1024. album_cover. |
| `Lyric card (1024x1024)` | 1024x1024. lyric_card. |
| `Audiogram - wide (1280x720)` | 1280x720. ag_wide. |
| `Audiogram - vertical (576x1024)` | 576x1024. ag_vert. |
| `Podcast - episode art (1024x1024)` | 1024x1024. episode_art. |
| `Podcast - cover (1024x1024)` | 1024x1024. podcast_cover. |
| `Open Graph / blog (1216x640)` | 1216x640. og. |
| `Email - header (1216x640)` | 1216x640. email_header. |
| `Substack - hero (1216x640)` | 1216x640. substack. |
| `Patreon - post (1024x1280)` | 1024x1280. patreon. |
| `Channel - banner (1536x512)` | 1536x512. banner. |
| `End-card / CTA (1280x720)` | 1280x720. endcard. |
| `Quote background (1024x1024)` | 1024x1024. quote_bg. |
| `Lower-third plate (1280x720)` | 1280x720. lower_third. |
| `Food / tabletop (1024x1280)` | 1024x1280. food_tabletop. |
| `Shorts still (432x768)` | 432x768. shorts_still. |
| `Hook still (432x768)` | 432x768. hook_still. |
| `Product packshot (1024x1024)` | 1024x1024. packshot. |
| `Product lifestyle (1024x1280)` | 1024x1280. lifestyle. |
| `Desk setup (1280x720)` | 1280x720. desk_setup. |
| `Coming soon (1280x720)` | 1280x720. coming_soon. |
| `Slide title (1280x720)` | 1280x720. slide_title. |
| `Zoom / Meet background (1280x720)` | 1280x720. zoom_bg. |
| `Merch - tee (1024x1024)` | 1024x1024. merch_tee. |
| `Merch - mug (1024x1024)` | 1024x1024. merch_mug. |
| `Print poster (768x1152)` | 768x1152. poster. |

#### `look`

Type `COMBO`. Range / default: none.

Optional Cinema Rack starter.

**How it affects generation:** none leaves look to Style + Prompt. A pick splices Klein still language into Enhance context. Full 13-axis desk is labs/assist/cinema-rack.

**This graph:** `none`

**Other choices**

| Choice | What it does |
| --- | --- |
| `none` | Off. Style + Prompt own look. |
| `Noir interrogation` | rec_noir_push |
| `Locked portrait` | rec_locked_portrait |
| `Golden wide` | rec_golden_wide |
| `Handheld documentary` | rec_handheld_doc |
| `Vertical hook` | rec_vertical_hook |
| `Rain track` | rec_rain_track |
| `Product orbit` | rec_orbit_product |
| `Drone reveal` | rec_drone_reveal |
| `Night bible` | rec_identity_night |
| `Western noon` | rec_western_noon |
| `Slow push to eyes` | rec_slow_push_eyes |
| `FPV dive` | rec_fpv_dive |
| `Match-cut AV` | rec_match_cut_ltx |
| `Fog push` | rec_fog_push |
| `Body-cam sprint` | rec_bodycam_sprint |
| `Bounce beauty` | rec_romcom_beauty |
| `Overcast wide` | rec_overcast_wide |
| `Macro pour` | rec_macro_pour |
| `Crane reveal` | rec_crane_reveal |
| `Split diopter two-plane` | rec_split_diopter |
| `Night practical push` | rec_night_practical_push |
| `Hyperlapse path` | rec_hyperlapse |
| `Talking MCU` | rec_talking_mcu |
| `Anamorphic-class night` | rec_anamorphic_night |

#### `width`

Type `INT`. Range / default: 16-2048, step 16.

Custom width.

**How it affects generation:** Used when Format is Custom. Presets ignore this widget at Queue.

**This graph:** `1024`

#### `height`

Type `INT`. Range / default: 16-2048, step 16.

Custom height.

**How it affects generation:** Used when Format is Custom. Presets ignore this widget at Queue.

**This graph:** `1024`

#### `batch_size`

Type `INT`. Range / default: 1-4.

How many stills in one Run.

**How it affects generation:** Large canvases stay at 1.

**This graph:** `1`

#### `size_mode`

Type `COMBO`. Range / default: Match input / Force format.

Match a loaded still's aspect, or keep Format / platform.

**How it affects generation:** Match input picks the nearest aspect catalog row when a still is loaded. Force format keeps the Format pick. No still: authored format. Detail does not change size.

**This graph:** `Match input`

### `EZImageUpscale` - Upscale still

Optional lanczos upscale after a still decode. none passes the tensor through.

!!! warning "Lab notes"

    Wired before SaveImage on stills, creator stills, and DCC still plates. One App dropdown drives every output.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `image` | in | `IMAGE` | Decoded still. |
| `IMAGE` | out | `IMAGE` | Possibly upscaled still. |
| `upscale` | out | `STRING` | Combo id for additional EZImageUpscale nodes. |

#### `upscale`

Type `COMBO`. Range / default: none / 2x / 4x / 4K.

Upscale mode.

**How it affects generation:** none is a passthrough. 2x and 4x are lanczos. 4K fits the still in a 3840x2160 box (portrait 2160x3840). No extra weights.

**This graph:** `none`

**Other choices**

| Choice | What it does |
| --- | --- |
| `none` | Pass through. |
| `2x` | Double pixels. |
| `4x` | Quadruple pixels. |
| `4K` | Fit in a 4K box. |

### `EZImageDescribe` - Describe image

Caption a source still so Prompt Enhance can name inventory and lettering. The caption is gated and unverified.

!!! warning "Lab notes"

    Off (default) returns empty and does not load the describe GGUF. Opt-in: download-llm --tier describe (Qwen2.5-VL-3B Apache). That 3B GGUF invents subjects at temperature 0, so the caption is gated before anything reads it: a sentence naming a person survives only when the DeepLabV3 person mask finds someone in the same still, and when the mask cannot answer (no weights, no torch, or EZ_PERSON_MASK=off) every person sentence is dropped. Hedged and atmosphere prose is cut and what is left is capped at 60 words. The status line names the cut; empty means the caption passed through untouched.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `image` | in | `IMAGE` | Source still. Lazy - skipped when enable is off. |
| `caption` | out | `STRING` | Gated caption - no unconfirmed people, no hedges, 60 words max - or empty. |

#### `enable`

Type `BOOLEAN`. Range / default: off.

Run the captioner.

**How it affects generation:** Off skips the VLM. On needs download-llm --tier describe, plus the cubic DeepLabV3 person-mask checkpoint for any person to survive the gate.

**This graph:** `false`

### `EZOptionalImage` - Optional reference stills

Optional example or reference stills. Empty is valid - Queue without a file.

!!! warning "Lab notes"

    Klein T2I Apps attach a present still via EZKleinRefCanvas. Three upload pickers plus one wired batch; every one of them may stay empty.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `image` | in | `IMAGE` | Optional wired still or batch, for an upstream node instead of a picked file. |
| `image` | out | `IMAGE` | Every present still as one batch, or empty. |
| `count` | out | `INT` | How many stills are present. A wired batch counts its batch size. |
| `has_image` | out | `BOOLEAN` | True when at least one still is present and references are not muted. |

#### `filename`

Type `COMBO`. Range / default: empty / input stills.

First still. Upload, drop, or pick one already on the drive. Empty is valid.

**How it affects generation:** Empty Queues a T2I. A pick loads from input/. Choose from outputs copies a durable file into input/. The reference card shows a thumbnail per slot.

#### `use_references`

Type `BOOLEAN`. Range / default: true.

Use references / References off.

**How it affects generation:** The mute. Off sends nothing to the model and queues text-to-image while keeping every pick, so the same setup can be A/B run. Any new pick turns it back on.

**This graph:** `true`

#### `filename_2`

Type `COMBO`. Range / default: empty / input stills.

Second still. Same picker as the first.

**How it affects generation:** Filled slots pass hidden ones. The App reveals this slot with + Add reference. Duplicate filenames are counted once.

#### `filename_3`

Type `COMBO`. Range / default: empty / input stills.

Third still. Same picker as the first.

**How it affects generation:** Revealed by + Add reference. Readable or missing files fail soft to text-to-image.
