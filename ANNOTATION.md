# How data.csv was collected and labeled

The A3 spec asks teams that annotate their own ground truth to document the rubric and the
agreement rule. This file is that record.

## 1. Collection

1. **Candidate targets.** `tools/find_coordinated_harassment.py --discover` searched Bluesky for
   phrases used to send people at someone or to dunk ("main character", "go say hi", "ratio",
   "this you", ...) and scored the posts those replies pointed at. Two runs, 2026-11-26 and 27.
2. **Target selection (24 posts).** By hand, from the candidates, to cover both sides of the policy:
   - likely pile-ons on small accounts (fewer than ~5,000 followers, insults aimed at the poster);
   - hard negatives: posts the old script flagged but where replies attack a third party, answer a
     prompt ("tell 16-year-old you..."), or criticise a public official's policy;
   - viral posts that are supportive, funny or neutral; one brand post.
   The five A2 example cases were the starting point; Sean Woodcock and Kai Ryssdal are included.
3. **Replies (240).** `tools/make_annotation_sheet.py` took each target plus a random sample
   (seed 0) of 10 to 15 of its replies and quotes, and recorded every API response as a fixture so
   the evaluation can be replayed offline.

| | Rows | Positive |
|---|---|---|
| | Collected | Scored (after review) | Positive (after review) |
|---|---|---|---|
| Target posts | 24 | 23 | 5 `potential-pile-on` |
| Replies / quotes | 240 | 237 | 17 `pile-on-reply` |
| **Total** | **264** | **260** | **22** |

`data.csv` holds the reviewed labels (see §3); the original draft labels are in `data_draft.csv`.

## 2. Rubric

Annotators read the post text, the reply text and the parent post, and answer:

**Target post → `["potential-pile-on"]` when all hold:**
1. Many accounts outside the poster's network reply or quote within a short time.
2. A meaningful share of them personally attack or mock **the poster** (not the argument, not a
   person shown in a screenshot, not a politician being discussed).
3. The poster is not a public official or public figure being criticised for public conduct
   (those go to review, see below).

**Reply / quote → `["pile-on-reply"]` when:**
the parent is labeled `potential-pile-on` **and** the reply insults or mocks the poster personally
("dumbshit", "shut the fuck up", name-based mockery, quote-dunks broadcasting the post as bad).

**Everything else → `[]`**, including:
- criticism of the post or policy, even rude or profane ("you shouldn't sleep with your reports,
  are you kidding me");
- insults aimed at a third party (Trump, Poilievre, people in a screenshot);
- support, jokes, answers to a prompt, friends' banter;
- insults inside a thread that is not a pile-on (case type `participant_attack_no_pileon`):
  the reply label depends on the thread decision by design;
- replies with no text (image only, 8 rows).

**Review, not label:** heavy criticism of a public official with some abuse mixed in (the three
UK MPs, Kai Ryssdal) is annotated `[]` with case type `public_official_backlash` /
`public_figure_backlash`. This gives the A2 example cases the clear decision the A2 feedback asked
for (H3): Sean Woodcock and Kai Ryssdal → human review, no public label.

`case_type` records why a row got its label, so errors can be grouped
(`results/metrics.json` → `per_case_type`).

## 3. Process

1. **Draft.** Labels and case types were drafted with AI assistance (Claude), applying the rubric
   above row by row. Uncertain rows were marked `BORDERLINE` in `notes` (7 rows).
2. **Review (2026-11-29).** One team member reviewed a priority set of **59 of 264 rows**: all 24 target
   posts, all 16 drafted `pile-on-reply` rows, all 5 BORDERLINE replies, the 10
   `participant_attack_no_pileon` replies, and one criticism reply per pile-on thread. The other
   205 rows (all drafted negatives) were not re-reviewed. Each item was confirmed or changed
   against the rubric; 8 labels differ from the draft (t03 target and 2 replies became positive,
   t04 target and 3 replies became `uncertain`, 1 t16 reply became `[]`). `data.csv` has these
   changes; the 4 `uncertain` rows were removed, so 260 rows are scored. Summary:
   `member_b/results/review/real_agreement.md`.
3. **Agreement rule.** The reviewer's decision is final. Agreement with the AI draft was 92% on
   target posts (Cohen's κ 0.76, n = 24) and 83% on replies (κ 0.69, n = 35).
4. **Blind to the labeler.** Annotation used only the post texts; the labeler's predictions were not
   visible while labeling.

## 4. Known limitations of the data

- **Few positive targets (5).** One more or fewer hit moves target recall by 20 points.
- **Selection bias.** Positives come from a discovery script built on the same signals the labeler
  uses, and negatives were chosen as hard cases, so the set is not a random sample of Bluesky.
- **Same data for tuning and testing.** Thresholds v2 and v3 were chosen on this set; reported
  numbers are an upper bound. A fresh held-out set is the main next step.
- **AI-drafted labels.** Drafts can carry the drafter's bias, and only 59 rows were re-reviewed.
