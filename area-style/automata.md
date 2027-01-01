# Automata, games and decidability: how the well-written papers do it
From 19 papers (December 2026), most read in the introduction, the model and one main argument. The choice of papers is
a reader's judgment.

**Learn from first:** Lehtinen-Prakash, *The 2-token theorem* (one theorem, easy cases as warm-ups) · Löding-Walukiewicz, *Minimal history-deterministic
co-Büchi automata* (definitions through running examples) · Künnemann et al., *Coverability in VASS revisited* (several matching bounds, few words) · Boker-
Lehtinen, *Token games and history-deterministic quantitative automata* (many answers in one table) · Ohlmann, *Characterizing positionality* (overview,
proof picture) · Czerwiński et al., *The reachability problem for Petri nets is not elementary* (a hard reduction through a small language) · Chistikov et
al., *The big-O problem* and Daviaud et al., *When are emptiness and containment decidable for probabilistic automata?* (classification by one
parameter) · Fijalkow et al., *Two recursively inseparable problems for probabilistic automata* (gap undecidability in 12 pages) · Drabik et al.,
*Fine-grained complexity of ambiguity problems* (technical overview) · Paul et al., *Resolving nondeterminism by chance* · Almagor-Arbel-Sheinvald, *A
complexity bound for determinisation of min-plus weighted automata* (model learned from a picture on page 1).

## Usual ranges
Abstract 85-320 words, mostly below 250. Introduction 670-2230 words with one exception. At most 5 numbered statements there, of 10-60 words. First figure by page
2-8, usually 3-10 figures in all.

## Moves of this area
1. **Draw the first automaton and run a word through it**, by page 2 or 3. One small automaton where the definition holds, one where it fails.
2. **Give every game as a round**: who moves, in what order, what each sees, who wins. Then what it compares. Dispose of the easy direction in one
   sentence and say which direction has content.
3. **Name each decision problem once, in a fixed form** (input, question). Theorems then use the name and stay short. The class of strategies or the memory
   allowed is a modifier.
4. **One parameter orders the results** (ambiguity, memory, number of rivals). Put many bounds in one table with a theorem number in each row; walk down the
   rows in the text. A negative result is the reason to restrict to the next row.
5. **Short theorem, one sentence on its place, one on its proof.** Which known result it strengthens, why it is the best possible, what it reduces to.
6. **Explain a gap result by its two cases** and by what an algorithm may do in between.
7. **Interface before construction.** List the properties the built automaton will have, show that they give the theorem, then build it, then check them. The
   strongest move of the set.
8. **Say how the opponent or a dishonest word could cheat, and why that does not pay**, before the formulas. Show the naive gadget, name the cheat, add the
   checker.
9. **Draw the gadget**, the order of commitments, and the map of reductions. The caption says what to see.
10. **A small language for constructions** (counter programs, trial machines) when transitions would hide the idea.
11. **Say what the memory must hold and who tests it** before proving a memory bound.
12. **Overview = aim, obstacle, key observation, construction**, before notation. Constants, encodings and degenerate cases stay out. Order the overview by
    obstacle, not by section.
13. **Warm-up with the same skeleton**, then what breaks.
14. **Recall the hard source problem as a numbered fact** just before it is used.
15. **Prior work as a story of exact claims**: what was shown, for which class, what stayed open, what is reused. Tell the part that creates the question
    before the theorem that answers it.
16. **One name per role**: automaton, resolver, opponent, word. A letter or a role that changes its name between sections costs the reader every time.
17. **Sections open with the goal and the reason for the split**; one pace throughout: a section three times as compressed as its neighbours needs a plan, an
    algorithm in display, or a lemma split off.
18. **End with named open cases**, the next class or parameter value, not with a restatement.

## Where this meets the house style
- House style wants formal theorems in the introduction. Keep the headline results formal and short, at most about four; the others go to the table and one
  sentence each.
- Don't copy from these papers: opening on the field or on applications, bulleted contributions, page-long roadmaps, a conclusion that restates, sentences
  of 25-35 words.
