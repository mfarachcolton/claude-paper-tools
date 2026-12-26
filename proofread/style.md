# House style: what Martín Farach-Colton's best-written papers do

Distilled in October 2026 from a writing-quality reading of 68 of his papers. The models, best first:

1. Optimal Bounds for Open Addressing Without Reordering (arXiv 2501.02305)
2. Online List Labeling: Breaking the log² n Barrier (FOCS '22 / SICOMP; arXiv 2203.02763)
3. The LCA Problem Revisited (LATIN 2000)
4. Tight Bounds for Monotone Minimal Perfect Hashing (SODA '23 / TALG; arXiv 2207.10556)
5. Tight Bounds for Memory Allocation With and Without Request Fragmentation (SODA '27; arXiv 2608.28462)
6. Nearly Optimal List Labeling (arXiv 2405.00807)
7. Cache-Oblivious B-Trees (SICOMP 2005)
8. The Level Ancestor Problem Simplified (TCS 2004)
9. Layered List Labeling (arXiv 2404.16623)
10. Iceberg Hashing (JACM 2023; arXiv 2109.04548)

The same reading found what pulls his weaker papers down. Those faults are listed under "Fix on sight" below.
The section "Lessons from Pinker" (added November 2026, from the user's copy of *The Sense of Style*) adds general
principles of clear writing, adapted to papers.

## The arc of the introduction

- **Open on the problem, not on the field.** The first sentence says what the problem is and why it is basic. Examples:
  "In this paper, we revisit one of the simplest problems in data structures: …", and "Introduced in the early
  1960s and 70s, the memory allocation problem is one of the oldest and most basic problems in computer science."
  Don't open with a generic line such as "Hash tables are fundamental data structures."
- **Tell the history as a story with a tension.** Give who conjectured what and when, what is known, and why the
  obvious approaches stall. Good papers name the barrier and say what any solution *must* do. Example: "if an
  algorithm is to beat the O(log² n) bound, then the algorithm must be both randomized and non-smooth." That makes
  the result feel inevitable.
- **Pose the question explicitly.** Use a displayed, numbered question (`Question 1.`), or one plain sentence such as
  "We consider the following basic question: …". Results are then stated as answers to it.
- **Run-in paragraph headings carry the structure.** These are bold or `\paragraph{}` lead-ins ending in a period.
  Examples: `Background.`, `This paper: <name>.`, `Breaking through the log² n barrier.`,
  `An unexpected tool: history independence.`, `Related work.`, `Paper outline.`
  Headings name ideas, not generic slots.
- **State results precisely and early.** Give a formal theorem in the introduction, with the parameter regime. Then
  write one sentence on why it is surprising or what it settles, e.g. "Thus, somewhat surprisingly, the
  O(n log log log u) bound … is asymptotically optimal." Mention matching lower bounds whenever they exist.
- **Concrete motivation, not a list of applications.** One well-chosen example beats a citation list. Example: the OS
  page table is used to justify why the number of fragments must be bounded. Turn the motivation into the model
  ("With this goal in mind, we say that …").

## Explaining technique

- **Intuition before formalism, always.** Every non-trivial construction gets a "Technical overview" or
  "High-level approach" section before the proofs.
- **Show the naive idea, show why it fails, then show the fix.** "Why not take this approach to the extreme? … To see
  the problem with such an approach, …" Name each obstacle ("the Deadweight Problem", "the coupon-collector
  bottleneck"), then resolve it.
- **Build up in stages.** LCA Revisited goes naive table → sparse table → blocking → ±1 trick → "We are now
  basically done." Level Ancestor goes table → jump pointers → ladders → macro/micro trees. Each stage fixes one
  defect of the previous stage.
- **Give a toy example before the general lemma.** If there is a simple w.h.p. argument, give it before the hard one.
- **Say what a proposition means before proving it.** Before a dense proof, give a short "proof outline" or "the basic
  idea is as follows". When a heuristic argument almost works, say honestly where it fails.
- **Explain names.** If you call something "elastic hashing" or a "Zeno walk", say why in one sentence.

## Sentences

- **Plain, exact and economical.** Short declarative sentences, active voice, "we" for the authors. One idea per
  sentence. Prefer "we show" to "it is shown", and "use" to "make use of".
- **Precise claims with honest qualifiers.** Use "somewhat surprisingly", "it is natural to ask", "a key insight,
  however, is". Never "remarkably" or "astonishing" more than once per paper, and never "revolutionize", "novel"
  (more than once) or "substantial" without a number.
- **Rhetorical questions are allowed, one at a time,** to turn the argument: "Why not, for example, break each request
  of size s into s different fragments each of size 1?"
- **Vivid when it earns its place, never cute for its own sake.** Examples: "the jump-pointer transports us halfway
  there, the ladder climb carries us the rest", and "One of the great ironies in the study of hashing".
- **Terminology:** define a term once (in bold or italic) at first use, then use exactly that term. Don't alternate
  "frontyard"/"front yard" or "resizable"/"resizeable".
- **Elements are "in" a set, never "of" a set:** "the keys in S", "each element in S", "every item in the
  array". Never "the keys of S" or "elements of the set". This applies only to membership: "the size of S" and
  "a subset of S" stay as they are.
- **`xy/ab`, not `xy/(ab)`** (the user's rule for all papers and talks): a product in the denominator of an inline
  fraction gets no parentheses: `$\log\log n/d\log\phi_d$`, `$dm/ny$`, `$e^{-t/12n}$`. Keep them around a sum, a
  difference or a fraction (`/(d-1)`, `(n/y)/(n/d)`) and where they belong to something else (`(8d)!`).
- **Math in prose:** say in words what a bound means at least once ("that is, the hash table can be filled
  completely"). Don't start a sentence with a symbol.

## Organization

- **Abstract and introduction are written separately.** The abstract is a self-contained 5–8 sentence summary. The
  introduction must NOT reuse the abstract as its first paragraph. This was the most common fault in the weaker papers.
- **Related work is comparative, not a list.** Each sentence says how prior work relates to this paper ("does not
  apply when s ≪ n because …"). It is not a list of "X showed O(·)" entries. A short summary table is welcome.
- **A paper outline paragraph** ends the introduction.
- **A conclusion is optional in a theory paper, and usually better left out.** Judge a conclusion by its kind:
  - One that restates the highlights of the introduction is bad. Suggest deleting it.
  - One about open problems or future work is fine.
  - One that draws broader lessons from understanding the paper is fine, but rare.
  Most papers have nothing good to say in the last two kinds, so don't ask for a conclusion in a theory paper, and
  don't flag its absence.
- **Applied papers (systems, experiments) need a conclusion,** because referees insist on one. If it is missing, flag
  it. A short, plain one is enough.
- **Consistent numbering and references.** "Lemma 2.1" must not later be cited as "Corollary 2.1". Theorems stated
  informally in the intro point to their formal versions ("Formalized in Theorem 2").

## Lessons from Pinker, *The Sense of Style* (2014)

These are paraphrased from the book and adapted to theory and systems papers. Where they disagree with the sections
above, the sections above win, because they describe how the user actually writes.

### The stance: show the reader something

- **Write in classic style.** The writer has seen something true and points the reader at it, as in a conversation
  between equals. For a paper, this means presenting the result and why it holds with confidence, not defending
  oneself on every line. Abstract ideas are fine. Treat them as objects the reader can watch: a probe sequence, an
  array filling up, an adversary choosing the next request.
- **The curse of knowledge is the main cause of unclear writing.** Authors forget what it was like not to know their
  own notation, abbreviations and intermediate lemmas. When proofreading, read as a smart outsider to the subfield:
  - Spell out abbreviations that are only defined once and used rarely, unless they are standard in the field.
    Flag one-off acronyms invented for this paper.
  - Ask for a few words of explanation, or an example, the first time a technical term appears. One concrete
    instance (n = 8, a specific insertion order) often does more than a paragraph of definitions.
  - Name things by what they are, not by their role in the proof. "The keys inserted after time t" beats "the set
    A₂" if A₂ appears only twice. Use transparent names over arbitrary labels.
  - Prefer the phenomenon to the jargon chunk where it costs only a few words: "the more elements are moved, the
    longer each insertion takes" before "insertion cost is monotone in the relabeling volume".
- **Talk about the subject, not the profession.** Open with the problem, not with "In recent years, researchers have
  become interested in …". This is the same rule as "open on the problem, not on the field" above.

### Habits to cut (they all come from writing about the writing instead of the subject)

- **Metadiscourse and signposting.** A long roadmap of what each subsection will do makes the reader remember a table of
  contents before seeing any content. Keep the one "Paper outline" paragraph. Elsewhere, refer to the ideas, not to
  the text ("we now bound the number of exposed balls", not "in this subsection we present an analysis of …"). A
  question can open a section better than an announcement.
- **Summaries say it again in new words.** A closing summary restates the point so it stands alone. It does not paste
  in sentences from earlier sections. Pinker's advice to end with a restating conclusion does not apply to theory
  papers; see "Organization" above.
- **Compulsive hedging.** "Somewhat", "relatively", "arguably", "to some extent" and "we believe" on every claim weaken
  the claims that are certain. Hedge only what is actually uncertain, once, and say what the uncertainty is. In
  theory papers the theorem statement *is* the hedge: its hypotheses say exactly when it holds.
- **Intensifiers.** "Very", "highly" and "extremely" usually make a claim weaker, not stronger. "Tight" is stronger than
  "very tight". This extends the hype-word rule above.
- **Shudder quotes.** Putting a word in quotes to distance oneself from it signals discomfort. Use the word or replace
  it. Quotes are still right for a term being introduced or mentioned as a word.
- **Clichés and mixed metaphors.** A stale idiom makes the reader stop picturing anything. If an image is used, it
  should be fresh and literally sensible, like the ladder climb in Level Ancestor.
- **Metaconcepts.** Words such as approach, framework, level, issue, process, model, perspective, factor, strategy
  and setting are often packing material. Delete them and say what happens: "at the level of the data structure" →
  "in the data structure"; "the issue of space usage" → "space".
- **Zombie nouns.** Nominalizations hide who did what. "The insertion of x causes the triggering of a rebuild" →
  "inserting x triggers a rebuild". "Our approach is contributive to" → "our approach contributes to". The same goes
  for light verbs: "perform an analysis of" → "analyze", "make use of" → "use", "give a proof that" → "prove".
- **Absent-minded passives.** "It is shown that …" or "the elements are moved" hides the agent when the agent
  matters. Use "we" for the authors and name the algorithm or adversary that acts. Keep a passive when the thing acted
  on is the topic, or when the agent is unimportant.

### Sentences: let the reader build the tree

- **Every word costs the reader twice:** once to fit it into the sentence and once to hold it in memory. Cut padding:
  "is able to" → "can", "in order to" → "to", "due to the fact that" → "because", "for the purpose of" → "to",
  "it is the case that" → (delete), "in the event that" → "if".
- **Don't over-cut, though.** Articles and the relative "that"/"which" help the reader parse. Telegraphic technical
  prose ("Algorithm moves element to next free slot, updates counter") is harder to read, not easier.
- **Put heavy and new material last.** A sentence can be long if its complex part comes at the end. Watch for:
  - Long modifiers before the head. "The amortized expected worst-case per-operation relabeling cost bound" →
    "the bound on the expected relabeling cost per operation, amortized over …".
  - Noun piles. Three or more nouns in a row usually need a preposition or two.
  - A clause stuck in the middle of another clause. Split the sentence into two.
- **Given before new.** Start a sentence with what the reader already knows, often the object just discussed, and end
  with the new claim. This is also why a passive is sometimes the right choice.
- **Watch for garden paths and misattached modifiers.** Authors can't see their own ambiguities because they know the
  intended parse. Look for:
  - A modifier that the reader can attach to the wrong phrase, like a "with high probability" placed where it could
    go with either of two events.
  - A dropped "that" that makes a noun look like the object of the verb.
  - A word whose most common meaning is the wrong one here.
  Move the modifier next to what it modifies, or rewrite.
- **Parallel structure for parallel ideas.** When two cases, bounds or algorithms are compared, write them in the same
  syntax and the same order. Change only what differs.
- **Scope words go next to what they govern.** Words such as "only", "not", "at most", "each" and "because" go
  directly before the thing they apply to. "We only use this for small items" → "we use this only for small items".

### Coherence across sentences and paragraphs

- **Outline first; paragraphs are branches.** A paper is a tree of claims. Each paragraph should develop one branch,
  and a paragraph break should come where the topic changes, not in the middle of a thought.
- **Topic up front, point up front.** The reader needs to know what a paragraph is about, and what it is trying to show,
  before the details. Don't bury the lemma's purpose after its proof.
- **Keep the topic in the subject position.** When a paragraph is about the algorithm, its sentences should mostly have
  the algorithm, or its parts, as their subject.
- **Same thing, same word.** Don't use synonyms for variety: switching from "slot" to "cell" to "position" makes the
  reader wonder whether these are different objects. This reinforces the terminology rule above. Re-mentions may
  become more general ("the structure" after "the B-tree"), not more specific.
- **Make each logical link explicit, once.** Name the relation between consecutive sentences: similarity, contrast,
  example, generalization, exception, sequence, cause, result, or a violated expectation. Use "similarly", "in
  contrast", "for example", "in general", "then", "because", "therefore", "however". Missing links are the more
  common fault. If no connective fits, the argument has a gap.
- **Negation is expensive.** Deny only what a reader would plausibly believe, and set it up ("One might hope that … In
  fact, …"). Avoid stacked negatives ("it is not the case that no algorithm fails to …").
- **Proportion.** Space should track importance. A long digression or a minor case can swamp the main line; move it to
  a remark, a footnote or the appendix.

### Usage: real rules and bogus ones

- **Don't "fix" these. They are correct:**
  - A split infinitive ("to always move").
  - A sentence ending in a preposition.
  - A sentence starting with "And", "But" or "Because".
  - Singular "they".
  - "Data" as either singular or plural.
  - "Which" introducing a restrictive clause in American English.
  - "None is" and "none are".
  - "Between" with more than two items.
  - A dangling "given", "assuming", "considering" or "to summarize", when no other subject is plausible.
- **Do fix these:**
  - A dangling modifier that can latch onto the wrong subject. "Using the potential function, the bound follows" →
    "using the potential function, we obtain the bound".
  - A comma splice, which is two complete sentences joined by a comma. Use a period, a semicolon, a colon (when the
    second clause elaborates the first) or a conjunction. "However" and "therefore" can't join two clauses with only
    a comma.
  - A nonrestrictive clause with no commas around it, or a comma before a restrictive one.
  - A comma between subject and verb, or between verb and object.
  - A missing serial comma. Use the serial comma, and semicolons to separate list items that themselves contain commas.
  - Remote conditionals with "would" in the if-clause. "If we would use a larger array" → "if we used a larger array".
  - Tense or person that shifts within a passage without reason. Use the present for timeless mathematical facts ("Yao
    showed that uniform probing is optimal").
  - Words in a sense careful readers reject. "Comprise" means the whole contains the parts. "Refute" means disprove,
    not dispute. "Phenomena" and "criteria" are plural. Use "fewer" with counts.
  - "Very unique" and similar intensified absolutes.

## Fix on sight (the recurring errors in his weaker papers)

- Doubled words ("the the", "between between", "with with"), dropped words, and verb agreement ("algorithms
  scans", "a set of n point").
- Fixed phrases used wrongly: "have no affect" → "have no effect"; "principle difference" → "principal difference";
  "formally" for "formerly"; "allows for us to" → "allows us to"; "incur in" → "incur";
  "it is of the utmost importance to notice" → "note that".
- Misspelled names: Dijkstra, van Leeuwen, Chazelle, Pătrașcu.
- An abstract copied as the first paragraph of the introduction.
- Lists that repeat the same contributions three times (abstract, bullets, section).
- Hype vocabulary, and walls of numbers with no takeaway sentence.
- Inconsistent numbers for the same quantity in different places. Flag these; don't silently pick one.
