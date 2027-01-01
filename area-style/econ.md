# Economics and computation: how the well-written papers do it
From 20 readings of 19 papers (December 2026). A few introductions were read only in part. The choice of papers is a
reader's judgment.

**Learn from first:** Fadel-Segal, *The communication cost of selfishness* (one question, many answers) · Braverman-Mao-Schneider-Weinberg, *Selling to
a no-regret buyer* (one numerical example for three results) · Babaioff-Immorlica-Lucier-Weinberg, *A simple and approximately optimal mechanism
for an additive buyer* (staged motivation, warm-up proof) · Papadimitriou et al., *On the complexity of dynamic mechanism design* · Babaioff-Sharma-
Slivkins, *Characterizing truthful multi-armed bandit mechanisms* · Kleinberg-Leighton, *The value of knowing a demand curve* · Cesa-Bianchi et al., *A
regret analysis of bilateral trade* (map of results, pictures of hard cases) · Dütting-Roughgarden-Talgam-Cohen, *Simple versus optimal contracts* ·
Correa et al., *Prophet inequalities for i.i.d. random variables from an unknown distribution* · Beyhaghi-Kleinberg, *Pandora's problem with
nonobligatory inspection* · Cohen-Addad et al., *The invisible hand of dynamic market pricing* · Camara, *Computationally tractable choice*.

## Usual ranges
Abstract 90-300 words, 4-10 sentences. Introduction 1000-4400 words before related work. Question within the first few sentences or the
first two paragraphs. First result on page 2-4, mostly in words; more than half of these papers have no numbered theorem in the introduction, and where there
are some they take 25-90 words. 2-14 citations per 1000 words of introduction. Few pointers to later sections.

## Moves of this area
1. **A person with a decision comes first**: a seller, a bidder, an organizer. Not the field, not the model.
2. **Ask one question early, that every result answers.** It often compares two parties: with and without the information, honest and
   strategic, with and without the resource.
3. **Name the cost and keep the name.** Define it as a difference between two parties' outcomes.
4. **Let the obvious policy play, with numbers.** Compute what it earns in an example the reader can check by hand. Then ask how much
   better one can do. After the result, return to the example and ask where the gain or loss came from.
5. **Say what causes the cost, once, before the theorems.** Pair every "it costs" with the case where the cost disappears.
6. **Results in words first, one map for all of them.** Axes: information, buyers' behaviour, resource. Table cells hold yes/no or a rate and a
   theorem number, at most about eight words; side conditions go to the caption.
7. **Each result provokes the next.** A hinge sentence before each: "If the trouble is cash, why not borrow?"
8. **After a bound, say when it means something**, where it is trivial, and how large T or n must be.
9. **Make a lower bound believable by its dilemma**: what informs the seller is what costs it. Draw the hard distribution beside what each
   price earns.
10. **Prior work appears where it creates the question**, in the introduction, with the exact gap. Then a related-work section ordered by distance
    along one stated difference. Economics and incentives come before tools borrowed from elsewhere.
11. **Defend modelling choices in plain words**: why this benchmark, this notion of truthfulness, this information.
12. **Gloss complexity for economists**: what an efficient test or its absence means for the designer.
13. **Smallest case first** in proofs (one item, two buyers, one piece), then what breaks, then the general argument with the same plan.
14. **Explain a construction by the job of each part** before any parameter. State what each parameter must guarantee before its value.

## A two-page summary for referees (EC)
Referees judge importance here first. None of the model papers has one, so this is inferred from their introductions. Order: why anybody should care (a scene and a
question); what was known, in three sentences; the example with its numbers; the main answer in words; why it is true, in one paragraph; two or three
further findings, each tied to the question; what it means beyond the model. At most three or four headings. Formulas only for the headline.

## Where this meets the house style
- House style wants a formal theorem early. Do this for the one or two headline results, in at most about 60 words. State the others in words, with the full
  theorem in its section.
- Don't copy from these papers: long sentences (means 23-32 words; ours are better), many footnotes, tables of contents, a
  conclusion that restates, an opening on the field. Do copy how they subordinate: because, so, although.
