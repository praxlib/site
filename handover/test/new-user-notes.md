# Notes from a first visit to the Method catalogue

# 1. Before use

The contents of `before.md`, unchanged, between the two rules. It was written before any command was run.

---

# Before I open the site

Written before running any command. I have not seen the site.

## Who I am and why I am here

I work in a small group that builds decoders for quantum error-correcting codes. My training is physics and hardware. A colleague said people use "belief propagation" for decoding. I have seen "BP" in paper titles. I have never used it. I do not know which field it comes from or what else it is called.

Someone sent me a link to this site. All I was told is that it is "a catalogue of methods across fields". I am on my phone. I have about fifteen minutes.

## What I want from the site

- **R1. Find it with my own words.** I want to type "belief propagation" or "BP" and land on the right entry. I should not need to know the site's own name for it.
- **R2. Find it from my problem.** I want to describe my problem ("decoding a quantum error-correcting code from syndrome measurements") without naming the method, and still be led to it or to something like it.
- **R3. A plain statement of what it is.** Two or three sentences I can understand as a physicist. What goes in, what comes out, what it does in between.
- **R4. Where it comes from and its other names.** Which field it started in. What other communities call it. I need this so I can search the literature and recognise it under another name.
- **R5. Whether it fits my problem.** What kind of problem it is for. What has to be true of the problem for it to work. In particular, whether it has been used for decoding, and for quantum codes, not only classical ones.
- **R6. When it fails.** Known ways it breaks or gives wrong answers. I want this stated plainly, not hidden. For my case I want to know if there is a known issue with quantum codes.
- **R7. What I need before I can use it.** Inputs, data, a model of the noise, maths background, software. A list I could check myself against.
- **R8. What it costs.** How it scales with problem size. Whether it is fast enough to matter for real-time decoding. Even a rough statement would help.
- **R9. Alternatives and neighbours.** What else people use for the same job and how this method compares. Links to related methods on the site.
- **R10. Where to read next.** Real references: a founding paper, a review, a textbook chapter. Enough detail (authors, year, title) that I can find them.
- **R11. Reasons to trust it.** Who wrote the entry. Where each claim comes from. When it was last checked. Whether the site says what it does not know. Without this I will not act on anything it says.
- **R12. It works on a phone, fast.** First screen makes sense without scrolling far. Text is readable. I can get to an answer in a few taps. I can get back to where I was.
- **R13. Words I can follow.** Terms from other fields are explained or linked the first time they appear. I should not need a second site open to read this one.

## What the site would have to tell me before I would act on it

- The source of each claim, so I can check it (R10, R11).
- The limits of the method, stated as clearly as the strengths (R6).
- Whether the entry is about my use (decoding quantum codes) or about a different use of the same method in another field (R5).
- How complete and how current the entry is (R11).

## What I expect the first screen to be

A search box near the top, with the site's name and one line saying what the site is. Below that, I expect a way to browse: probably a list of fields (physics, statistics, computer science and so on) or a list of method families. Maybe a few featured or recent entries. I expect a menu button in a corner because it is a phone. I expect an "about" link somewhere that says who runs it. I half expect a cookie banner or sign-up prompt in the way.

I expect that searching "belief propagation" gives a list of results with one clear top hit, and that tapping it opens a long article-style page, something like an encyclopedia entry.

---

# 2. The visit

How to read this log. "Found" is what the page printed. "Reaction" is mine. "I infer" marks my own reading of something the site did not say. Quotes are copied exactly. I ran every command from `/home/claude/work/catalogue_build`. I looked at the saved pictures for steps 1, 2, 3, 4, 5, 6 and 18. The picture for step 3 came out too small to read, so I used the printed words for that page.

Things the helper could not show me: how fast pages load, how scrolling feels, and whether the phone's back button works. I say nothing about those. I also could not time the visit. Twenty-five steps is my guess at what a hurried fifteen minutes holds. It may be a little more.

Where I say how far down a page something is, I am estimating from the picture. I assume a phone screen about 844 px tall, because the shortest pages the helper reported were 844 px.

### Step 1. Open the first screen

- **Trying to do:** see what the site is and where to type.
- **Command:** `node browser.js open home`
- **Expected:** site name, one line about the site, a search box, a list of fields to browse, a menu button, maybe a cookie banner.
- **Found:** Title "Method catalogue". Four menu words: Search, Tree, Grid, About. Then fourteen small squares with two letters each (Ia, Id, Fb, Ir, Mm, Gb, Sp, Mp, Kf, Fw, Vi, Ff, Be, Dd). Some are coloured, some are outlines. Then the heading "Find the method another field already uses" and the line "Look up a method by any name a field gives it, or describe your problem in plain words." Then a search box labelled "Search methods, problems and any field's own words". In the picture the box shows the grey hint "for example: belief propagation". Below that, "What are you trying to do?" with four aims: Estimate, Calculate, Choose, Check. Then "Browse by field". Then "What is in it today": "14 method records, 10 problems, 12 recorded uses and 12 sources." Then a dashed box: "Every claim here is unchecked." and "Treat each line as a lead to follow up in the source." No cookie banner. No sign-up.
- **Reaction:**
  - Good: the heading, the one-line pitch and the search box all sit on the first screen. No banner in the way. The hint in the box was my exact phrase, which told me at once that my method is here.
  - The fourteen squares come first and have no label. I did not know what they were. I looked for "Bp" and did not find it. The explanation is far down the page: "A square with a colour has a recorded use; the colour is the aim of the problem it is used for." It sits about a full screen further down, so I only met it after scrolling.
  - "Tree" and "Grid" in the menu meant nothing to me yet.
  - I read "14 method records" twice. This is a very small catalogue. I had expected thousands.
  - "Every claim here is unchecked." This changed my trust straight away, in two directions. I trust the site's honesty more. I trust its content less. I noted that I must check anything I take away.
  - "working copy" appears in the page title and footer. I took it to mean a draft. The site does not define it on this page.

### Step 2. Search with the name I was given

- **Trying to do:** find the entry for the method.
- **Command:** `node browser.js search "belief propagation"`
- **Expected:** a list of several results with one clear top hit called "Belief propagation".
- **Found:** "1 result for “belief propagation”". Under "Methods": "Sum-product algorithm", with the line "“belief propagation” is another name for this method in Artificial Intelligence. The catalogue files it as sum-product algorithm."
- **Reaction:** This worked well. The result has a different name from the one I typed, and the site told me why in one sentence. Without that sentence I would have thought the search had failed. I also learned something in the first minute: the method has a second name, "sum-product", and the name I know comes from artificial intelligence. I did not know either fact.

### Step 3. Open the method page

- **Trying to do:** find out what the method is and whether it fits decoding.
- **Command:** `node browser.js open m-sum-product`
- **Expected:** a long article: definition, history, maths, uses, references.
- **Found:** Not an article. A structured record, 3792 px tall. In order:
  - "Carried out by calculation. Used in 3 fields."
  - One sentence: "Each part of a network of linked unknowns keeps telling its neighbours what it now believes about them, until the beliefs settle."
  - "Also called belief propagation, in Artificial Intelligence. Sources write: BP; Pearl's belief propagation algorithm."
  - "The steps": five numbered lines. They start "Draw the unknowns, and the scores that link them, as a network." and end "Each unknown's answer is the product of the messages it received."
  - "Where it is used": three entries. The first is "Physics and Astronomy", "Problem: A correction for a quantum code", "Works within limits.", "Limit: On its own it does poorly on these codes, because many different errors look alike to it.", "Combined with, as the source writes it: BP+OSD", "Unchecked, 1 source." The other two are Artificial Intelligence ("How likely each value of each unknown is") and Computer Networks and Communications ("The message most likely sent", "Works.").
  - "How it is linked to other methods": Fast Fourier transform, Forward-backward algorithm and Kalman filter under "Can be derived as special cases of it". Max-product algorithm under "Same steps with one changed". Bethe approximation under "Gives the same result under conditions".
  - "Other fields": "Nobody has looked for this method in any other field yet."
  - "Packages that implement it": "No packages are recorded yet."
  - "Explained elsewhere": "The catalogue does not explain methods. It points to explanations." then "No explanation is linked yet."
  - "Sources behind this page": three papers, each with title, authors and year. All three are outside links.
- **Reaction:**
  - The best moment of the visit. My own problem is the first use listed. I did not expect a general catalogue to have quantum codes at all. It also gave me the warning I most needed: on its own the method "does poorly on these codes".
  - I infer that "many different errors look alike to it" is what my field calls degeneracy. The site does not use that word. I am guessing.
  - "BP+OSD" is not explained and is not a link. I do not know what OSD is.
  - "these codes": which codes? The problem is just "a quantum code". The source title says "Quantum LDPC". The page does not say whether the limit holds for the codes we use.
  - I read the steps twice. "unknowns" and "scores" are plain words, but I could not map them onto my problem. I infer the unknowns are the errors on each qubit and the scores come from the checks and the noise model. The page does not say. The steps did not tell me what I must supply or what comes out for a decoder.
  - Step 4 of the site's steps says "Repeat until the messages stop changing." Nothing says what happens if they never stop.
  - "Carried out by calculation." I read this twice and still do not know what it rules out.
  - The Kalman filter link helped me more than the summary sentence. I know Kalman filters from hardware work. "The network of unknowns has no loops, and every score is a bell curve" gave me a picture I could hold. The claim that the Fast Fourier transform is a special case surprised me. Its condition reads "Under conditions not yet put in plain words". I do not know whether to believe it.
  - "How common it is there: not stated." appears three times. Honest, but it leaves my question open.
  - "No packages are recorded yet." and "No explanation is linked yet." Two of the things I came for are empty.
  - By my estimate from the picture, "Where it is used" starts just below the first screen. One short swipe. That is close enough.
  - **Outside link I would have tapped:** "Decoding Across the Quantum LDPC Code Landscape", Roffe, White, Burton, Campbell, 2020 (arxiv.org). Reason: it is about my exact problem, and I want to see the limit and "BP+OSD" in the authors' words. I did not open it.
  - **Second outside link I would have tapped:** "Factor graphs and the sum-product algorithm", Kschischang, Frey, Loeliger, 2001 (doi.org). Reason: the title sounds like the place to learn the method. I do not know whether I could read it for free on a phone. I did not open it.

### Step 4. See the evidence for the quantum code use

- **Trying to do:** check what stands behind "Works within limits" and the limit.
- **Command:** `node browser.js open c-sum-product-used-in--fields-31--decode-quantum-code`
- **Expected:** a quoted sentence from the paper, with a page number.
- **Found:** A page headed "Sum-product algorithm is used in Physics and Astronomy for the problem: A correction for a quantum code." Then "Unchecked, 1 source." Then "Evidence 1 of 2" and "Evidence 2 of 2". Both name the same paper (Roffe and others, 2020) and the same place ("Section I"). Both say "The source says this in words.", "Name in the source: BP", "Works within limits", "Combined with: BP+OSD". Only the first has the "Limit" line. For the quote, both say: "Held in the claim file. Not printed here until a script has found them in the source." At the bottom: "Blind runs that agree: None yet", "Quote found by script: Not run yet", "Reviewed by a person: Not yet".
- **Reaction:**
  - No quote. This was the thing I tapped for. I understand the reason given, but it means I cannot judge the claim without leaving the site.
  - "Section I" is at least a place to look. That is useful.
  - "1 source" but "2" pieces of evidence from the same section of the same paper. I could not tell whether these are two passages or one passage entered twice. It made the evidence look thicker than it is.
  - "Blind runs that agree": I did not understand this phrase here.
  - Trust went down a little. The page is honest, but it adds nothing I can verify.

### Step 5. Open the problem page

- **Trying to do:** see what other methods people use for my problem.
- **Command:** `node browser.js open p-decode-quantum-code`
- **Expected:** a list of several decoding methods with a comparison.
- **Found:** "A correction for a quantum code". "Given: The results of the checks of a quantum code after errors have struck." "Wanted: A correction that undoes the errors." Under "Methods recorded for it": one entry, Sum-product algorithm. Then "Methods against fields", a grid with one row (Sp) and one column (PA) and one cell that says "limits". Then "Only fields with a recorded use appear as columns. Every other field is not looked at yet."
- **Reaction:**
  - The Given and Wanted lines are a fair plain statement of my problem. I recognised it.
  - Only one method. I know other decoders exist because my group uses them. So the catalogue cannot help me compare.
  - A grid with one cell tells me nothing on a phone.
  - The legend shows a coloured box with the word "works" next to a cell that says "limits". I first read it as a second result for my field. It is a sample for the legend. I had to look at the picture twice.
  - The legend lists "works, limits, short, or used". "short" is not explained.
  - The breadcrumb at the top is "Problems / Estimate / The message most likely sent". So the site treats my problem as a narrower case of classical decoding. That is a useful framing.

### Step 6. Search by describing my problem in a sentence

- **Trying to do:** test whether I could have found this without knowing the method's name.
- **Command:** `node browser.js search "decode a quantum error correcting code from syndrome measurements"`
- **Expected:** the quantum code problem page. The first screen said "describe your problem in plain words".
- **Found:** "Nothing found for “decode a quantum error correcting code from syndrome measurements”". Then: "The catalogue holds 14 methods and 10 problems so far, so most searches will find nothing. This search matches words; it does not understand meaning." Three tips: "Try the name your own field uses for the method.", "Try fewer words.", "Browse the problems by aim."
- **Reaction:** Disappointing, since the first screen invited exactly this. The no-result page is well written, though. It says why, and it says what to try. It did not make me feel I had done something wrong.

### Step 7. Fewer words

- **Trying to do:** follow the tip "Try fewer words."
- **Command:** `node browser.js search "quantum error correction"`
- **Expected:** not sure. Maybe nothing again.
- **Found:** "1 result for “quantum error correction”". Under "Problems": "A correction for a quantum code", "Aim: estimate. 1 method recorded."
- **Reaction:** It worked. So the problem can be found without the method's name, if I pick the right few words.

### Step 8. The abbreviation from paper titles

- **Trying to do:** check the short form I have actually seen.
- **Command:** `node browser.js search "BP"`
- **Expected:** the same method. Possibly some noise from other things called BP.
- **Found:** "1 result for “BP”". "“BP” is how a source writes its name in Artificial Intelligence. The catalogue files it as sum-product algorithm."
- **Reaction:** Found, with no noise. Good. But "in Artificial Intelligence" jarred. In step 4 the paper filed under physics also writes "BP". See step 12.

### Step 9. My field's term for the task

- **Trying to do:** search the way I would talk about the task at work.
- **Command:** `node browser.js search "syndrome decoding"`
- **Expected:** the quantum code problem.
- **Found:** "Nothing found for “syndrome decoding”". Same advice as step 6.
- **Reaction:** The search label says "any field's own words". "Syndrome" is my field's own word. It is not here.

### Step 10. One word

- **Trying to do:** the shortest version of my problem.
- **Command:** `node browser.js search "decoding"`
- **Expected:** both decoding problems. One of the listed sources is titled "Decoding Across the Quantum LDPC Code Landscape".
- **Found:** "Nothing found for “decoding”".
- **Reaction:** This surprised me. The site holds two decoding problems, but it calls them "The message most likely sent" and "A correction for a quantum code". The word "decoding" is not matched. I infer that the site's plain-word titles are the cause.

### Step 11. One more try

- **Trying to do:** last attempt with the word for the thing I build.
- **Command:** `node browser.js search "decoder"`
- **Expected:** by now, nothing.
- **Found:** "Nothing found for “decoder”".
- **Reaction:** Four of my five problem searches found nothing. A visitor who did not know the method's name, and who did not think of "quantum error correction", would likely leave here.

### Step 12. Evidence for the other names

- **Trying to do:** see where the names come from, and settle the "BP in Artificial Intelligence" doubt.
- **Command:** `node browser.js open c-sum-product-name--belief-propagation`
- **Expected:** a source for each name.
- **Found:** "Sum-product algorithm is also called “belief propagation” in Artificial Intelligence." "Unchecked, 2 sources." Evidence 1: Yedidia, Freeman, Weiss, 2004, "Section II", "The source says this in words.", "Name in the source: BP". No field is printed for it. Evidence 2: Kschischang, Frey, Loeliger, 2001, "Abstract", "No source says this in words. The steps in the source were compared with the steps on the method record.", "Name in the source: Pearl's belief propagation algorithm", "Field in the source: artificial intelligence". Quotes are held back as before.
- **Reaction:**
  - I read Evidence 2 three times. It says "No source says this in words", and two lines later it gives a "Name in the source". I infer it means the paper uses the name but does not say outright that the two methods are the same. The page does not say that.
  - The evidence that carries "BP" prints no field. The field line belongs to the other evidence. So the search line in step 8 ties "BP" to artificial intelligence more firmly than this page does.
  - "Pearl's" tells me a person is behind the name. No page tells me who Pearl is, when, or gives a reference.

### Step 13. How checking works

- **Trying to do:** decide how far to trust the site.
- **Command:** `node browser.js open about`
- **Expected:** who runs the site, who writes the entries, how they are reviewed.
- **Found:** "The catalogue records which methods are used in which fields, for which problems. It does not explain methods, rank them or say which to use." Then: "The claims were drafted from sources by an AI model and no check has been run on them." and "This copy shows unchecked ones so there is something to try." Five states for a claim: Unchecked, Checked, Reviewed, Disputed, Withdrawn. "Checked" means "Two runs that could not see each other gave the same answer, and a script found the quoted words in the source." A section "What a check does not show" includes "Two AI models can share the same mistake." and "A blank is not a finding." No person or organisation is named.
- **Reaction:**
  - This page should have been my second tap. The line "It does not explain methods, rank them or say which to use" resets what I can expect. Half of my needs are outside what the site says it does.
  - "drafted from sources by an AI model" with no check. That lowered my trust in every line I had read. The paper titles and the names are things I can verify in a minute. The verdicts ("Works", "Works within limits") I will not repeat to a colleague until I have read the source.
  - "Blind runs" from step 4 now makes sense.
  - "What a check does not show" raised my trust in the people behind it. They list the weak points of their own process.
  - I looked for a name, a group or a contact. I did not find one.

### Step 14. The wider problem

- **Trying to do:** look for other decoding methods one level up.
- **Command:** `node browser.js open p-decode-noisy-message`
- **Expected:** more methods than on the quantum page.
- **Found:** "The message most likely sent". "Given: A message that was sent with extra check symbols and arrived with errors." "Narrower problems: A correction for a quantum code". Methods recorded: Sum-product algorithm twice, once for each field. The grid has one row (Sp) and two columns: PA "limits", CNC "works".
- **Reaction:** Still one method. But the two cells side by side say something clear at a glance: it works for classical codes and works within limits for quantum ones. That is the one place the grid earned its space.

### Step 15. Evidence for the classical use

- **Trying to do:** see what "Works" rests on.
- **Command:** `node browser.js open c-sum-product-used-in--subfields-1705--decode-noisy-message`
- **Expected:** a classical coding paper.
- **Found:** "Unchecked, 2 sources." Evidence 1 is the same quantum paper (Roffe and others, 2020, "Section I"), "Name in the source: iterative belief propagation (BP)", "How it holds up: Works". Evidence 2 is Yedidia, Freeman, Weiss, 2004, "Section I", "Name in the source: sum-product algorithm", with no "How it holds up" line.
- **Reaction:** The "Works" verdict for classical codes rests on the introduction of a quantum paper. That is thin. I infer the site records what a source says, not a judgement of its own. Fine, but the word "Works" on the method page looks stronger than this.

### Step 16. The variant

- **Trying to do:** "keeps the single best fit" sounded like what a decoder wants. I wanted to see if this variant fits better.
- **Command:** `node browser.js open m-max-product`
- **Expected:** a page as full as the sum-product one.
- **Found:** "Max-product algorithm". "No use recorded yet." "Also called min-sum algorithm." "The steps have not been written for this record yet." "No use is recorded for this method yet. That means nobody has added one. It does not mean the method is unused." A link to the Viterbi algorithm as a special case.
- **Reaction:** Mostly empty. I gained one thing: "min-sum" is another name. I have seen "min-sum" in decoder papers and did not know it was tied to BP. The sentence "It does not mean the method is unused" is exactly the right thing to say on an empty page.

### Step 17. A name I know from physics

- **Trying to do:** "Bethe" is a physics word. I wanted to see how it connects.
- **Command:** `node browser.js open m-bethe-approximation`
- **Expected:** a statistical physics entry.
- **Found:** "Estimate a total over a large system of interacting parts from each part and each pair of neighbours alone, ignoring longer loops." Used in "Statistical and Nonlinear Physics", "Common there." Linked to sum-product: "Only at the points where the messages have stopped changing. Both are exact only when the network has no loops." "The steps have not been written for this record yet."
- **Reaction:** This is the cross-field link the site's heading promises, and for a physicist it is a good one. It also gave me the general limit: exact only with no loops. I infer "A total over every possible setting" means a partition function. The site does not use that term, so I could not be sure.

### Step 18. Browse by aim

- **Trying to do:** test the third tip from the failed search: "Browse the problems by aim."
- **Command:** `node browser.js open tree-problems`
- **Expected:** a list I would have to dig through.
- **Found:** A page 3555 px tall. Four aims, ten problems, each with Given and Wanted lines and its methods. My problem is under Estimate, then "How likely each value of each unknown is", then "The message most likely sent", then "A narrower problem: A correction for a quantum code".
- **Reaction:** Browsing works. With ten problems I can read the whole tree in a minute. I would have found my problem this way. By my estimate from the picture it is roughly one and a half screens down. Would I have picked "Estimate" as the aim for decoding? Probably, after reading "Work out what you cannot observe directly". This will not scale to a big catalogue, but today it is the surest way in.

### Step 19. Sources

- **Trying to do:** see all the reading the site can point me to.
- **Command:** `node browser.js open sources`
- **Expected:** a list sorted by topic or by method.
- **Found:** "Every paper and guide that a claim cites." Twelve entries, each with title, authors, year, "A paper" or "A guide", and "Cited by N claims". Three are about my method. The order follows no rule I could see. All links are outside the site.
- **Reaction:** The list is short and real-looking. I cannot confirm the papers exist without leaving. No journal names. No marker for which one to read first. The Kschischang paper is "Cited by 8 claims", the most of any, so much of what I read hangs on one paper.

### Step 20. My field's page

- **Trying to do:** see what else is filed under physics.
- **Command:** `node browser.js open f-fields-31`
- **Expected:** many physics methods.
- **Found:** "Physics and Astronomy". "A field from a borrowed tree of research fields. The catalogue files each use under the nearest one." Two methods: Bethe approximation and Sum-product algorithm.
- **Reaction:** Two entries. Nothing new. "a borrowed tree of research fields": borrowed from where? Not stated. "Physics and Astronomy" is a very wide label for quantum error correction.

### Step 21. The Grid menu item

- **Trying to do:** find out what "Grid" in the menu is.
- **Command:** `node browser.js open grids`
- **Expected:** one big table of methods against fields.
- **Found:** "A grid sets methods against fields for one problem at a time. Pick a problem." Seven problems listed, each with counts such as "1 methods, 1 fields" and "1 methods, 3 fields, with 2 narrower problems".
- **Reaction:** Every grid has one method. My problem is not listed by name. It is inside "How likely each value of each unknown is". The home page says ten problems and this list has seven. "1 methods, 1 fields" is a small wording slip. I backed out.

### Step 22. Adding and correcting

- **Trying to do:** find who is behind the site and how to report a doubt.
- **Command:** `node browser.js open contribute`
- **Expected:** a contact or a form.
- **Found:** "Contributing is not open yet." and "Until those jobs exist, this copy cannot take a new use, a new name or an error report."
- **Reaction:** No name and no contact. The method page has a link "Add to this page or flag an error" that leads here. The link offers something the site then says it cannot do.

### Step 23. The unexplained term

- **Trying to do:** find out what "OSD" in "BP+OSD" is.
- **Command:** `node browser.js search "OSD"`
- **Expected:** a method entry or at least a name match.
- **Found:** "Nothing found for “OSD”".
- **Reaction:** The site told me the method needs a partner for my problem, and cannot tell me what the partner is. This is the largest gap for my purpose.

### Step 24. The other name

- **Trying to do:** check that the name I learned in step 16 can be searched.
- **Command:** `node browser.js search "min-sum"`
- **Expected:** the max-product page.
- **Found:** "1 result for “min-sum”". "“min-sum algorithm” is another name for this method. The catalogue files it as max-product algorithm."
- **Reaction:** Name search is reliable. Every method name I typed was found and explained.

### Step 25. Evidence for the "no loops" limit

- **Trying to do:** see what backs the one general limit I found.
- **Command:** `node browser.js open c-bethe-approximation-agrees-with--sum-product`
- **Expected:** one piece of evidence with a place in the paper.
- **Found:** "Unchecked, 1 source." "Evidence 1 of 2" and "Evidence 2 of 2". Every printed line of the two is the same: same paper (Yedidia, Freeman, Weiss, 2004), "Where: Abstract", "The source says this in words.", and the same notice in place of the quote.
- **Reaction:** Two blocks that read as copies of each other. With the quotes hidden I cannot tell them apart. I stopped here. I had an answer, or a clear "the site does not have this", for each of my needs.

---

# 3. After use

## What I came away with

Things the site told me (all marked unchecked by the site itself):

- Belief propagation is filed as "Sum-product algorithm". "BP" is the short form. "Pearl's belief propagation algorithm" is another form.
- A close variant is "Max-product algorithm", "Also called min-sum algorithm."
- It passes messages around "a network of linked unknowns" until they "settle".
- It is recorded for my problem: "A correction for a quantum code", "Works within limits."
- The limit: "On its own it does poorly on these codes, because many different errors look alike to it." It is "Combined with" something the source writes as "BP+OSD".
- It is recorded as "Works" for classical codes ("The message most likely sent").
- It is tied to the Bethe approximation, and "Both are exact only when the network has no loops."
- The Kalman filter and the forward-backward algorithm are recorded as special cases.
- Three papers to read, one of them on quantum LDPC decoding.

Things I infer and the site did not say:

- The "look alike" limit is what my field calls degeneracy.
- "these codes" means quantum LDPC codes, from the source title.
- OSD is a second decoding stage run after BP. I do not know what the letters stand for.

In one line: the site turned a name I half knew into the right names to search for, one real warning, and three papers. It did not teach me the method and it says it does not try to.

## Each need from before, with its result

- **R1. Find it with my own words: met.** Search page: "1 result for “belief propagation”" and "The catalogue files it as sum-product algorithm." "BP" also gave one result.
- **R2. Find it from my problem: partly met.** My sentence gave "Nothing found". So did "syndrome decoding", "decoding" and "decoder". "quantum error correction" gave "A correction for a quantum code". The Tree page also lists it under Estimate. One of five searches worked.
- **R3. A plain statement of what it is: partly met.** Method page: "Each part of a network of linked unknowns keeps telling its neighbours what it now believes about them, until the beliefs settle." plus five steps. I got the idea. I could not map "unknowns" and "scores" to my problem, and nothing says what goes in or comes out. The site says "The catalogue does not explain methods." and "No explanation is linked yet."
- **R4. Where it comes from and its other names: partly met.** Names: "Also called belief propagation, in Artificial Intelligence. Sources write: BP; Pearl's belief propagation algorithm." Origin: no page I opened says where or when it began.
- **R5. Whether it fits my problem: partly met.** Method page: "Problem: A correction for a quantum code" and "Works within limits." That answers "has it been used on quantum codes". It does not say which codes, what must hold for it to work, or how common it is ("How common it is there: not stated.").
- **R6. When it fails: partly met.** "Limit: On its own it does poorly on these codes, because many different errors look alike to it." And on the Bethe link: "Both are exact only when the network has no loops." These are stated plainly, which I valued. Nothing on how poorly, or what happens when the messages do not settle.
- **R7. What I need before I can use it: not met.** "No packages are recorded yet." No page lists inputs, a noise model, or background needed.
- **R8. What it costs: not met.** No page I opened has a word on cost, speed or scaling.
- **R9. Alternatives and neighbours: partly met.** Neighbours: yes. "How it is linked to other methods" lists five, each with a condition. Alternatives for my problem: no. The problem page lists one method. The About page says the site does not "rank them or say which to use."
- **R10. Where to read next: met.** "Sources behind this page" gives three papers with title, authors, year and a link. One is on my exact problem. Limits: I did not open them, so I cannot confirm them. No journal names. No pointer to which to read first. No reference for the origin.
- **R11. Reasons to trust it: partly met.** The site told me exactly how far to trust it: "Every claim here is unchecked." and "The claims were drafted from sources by an AI model and no check has been run on them." Each claim names a source and a section. But the quotes are held back, nothing is checked, and no person or group is named. I can set my level of trust. I cannot verify one claim on the site.
- **R12. It works on a phone, fast: met, for what I could test.** Search box on the first screen. Two taps from the first screen to my problem. Text in the pictures is large and clear. Breadcrumbs lead back. No banner. I could not test load time or the back button. The unlabelled squares at the top were the one thing that slowed me.
- **R13. Words I can follow: partly met.** The site uses plain words everywhere. I could read every sentence. But the plain words hide the terms I need to search with: "unknowns", "scores", "bell curve", "A total over every possible setting". And a few terms are not explained at all: "OSD", "Carried out by calculation", "short", "a borrowed tree of research fields".

## Needs that only became clear after using the site

- **A1. Show me the source's own words behind a claim. Not met.** Claim pages say: "Held in the claim file. Not printed here until a script has found them in the source." Once I knew every claim was unchecked, the quote was the one thing that would let me judge a claim myself.
- **A2. Give the standard term beside each plain word. Not met.** The plain words helped me read and then stopped me searching. I need "unknowns", "scores" and "many different errors look alike" paired with the terms the papers use.
- **A3. Explain or link whatever the method is "combined with". Not met.** "Combined with, as the source writes it: BP+OSD". `search "OSD"` gave "Nothing found for “OSD”".
- **A4. Find my problem by my field's everyday words. Not met.** "decoding", "decoder" and "syndrome decoding" all gave "Nothing found".
- **A5. Say which codes a limit applies to. Not met.** The limit says "these codes". The problem says "a quantum code". Only a source title says "Quantum LDPC".
- **A6. Tell me whether a short list means "only one exists" or "nobody has looked". Met.** Problem page: "Every other field is not looked at yet." Method page: "a field missing from this page is a blank, not a finding." Max-product page: "It does not mean the method is unused."
- **A7. Define the verdict words. Partly met.** The legend says "The word says how well it holds up: works, limits, short, or used when the source does not say." It does not define each word. I do not know what "short" means or how "Works" was decided.
- **A8. Tell me whether two pieces of evidence are independent. Not met.** Claim pages say "Unchecked, 1 source." above "Evidence 1 of 2" and "Evidence 2 of 2" from the same paper and section.
- **A9. Give me a person, or a way to report an error. Not met.** "Contributing is not open yet." No name or contact on any page I opened.
- **A10. Tell me what my own field calls the method. Partly met.** The method page gives the name for artificial intelligence only. The name used by the physics source ("BP") is on the claim page, not on the method page.
- **A11. Say what to do when the steps do not finish. Not met.** "Repeat until the messages stop changing." Nothing follows about what happens otherwise.

## What I still need before I could use this method in my own work

1. A proper explanation of the method, with the standard terms and the maths.
2. How to set up my code as the "network": what the unknowns are, what the scores are, and where the noise model and the measured checks go in.
3. What OSD is, how it is joined to BP, and what the pair costs.
4. Which code families the "does poorly" limit applies to, and how bad it is, with numbers.
5. What happens when the messages do not settle, and how many rounds people run.
6. Running cost and speed against the decoders we use now.
7. Whether it copes with faulty measurements and repeated rounds of checks. The site says nothing on this.
8. Software I can run.
9. My own reading of the sources, since the site says every claim is unchecked.

## Where I would go next

1. The Roffe, White, Burton, Campbell 2020 paper, starting at Section I, which is where the site says its claims come from.
2. The Kschischang, Frey, Loeliger 2001 paper to learn the method itself.
3. A literature search using the names I now have: "sum-product", "min-sum", "BP+OSD".
4. My colleague, with better questions than I had fifteen minutes ago.

## Would I come back

Yes, for one job: to translate a method name between fields. That is what the site did well and fast. I typed a name from one field and got the filing name, the other names, a variant, and links to methods I already know, in two taps. I would use it again the next time I meet a method name I half know.

No, for learning a method or choosing one. The site says it does not do that.

What would make me leave:

- Finding that one of the claims I took away is wrong when I read the source.
- Coming back later and finding everything still "unchecked".
- More empty searches for words my field uses every day.
- Still only one method for each problem.
- Still no quotes on the claim pages.

---

# 4. Requirements table

| Id | The need | When it arose | Result | Page and words that show it |
|---|---|---|---|---|
| R1 | Find it with my own words | Before | Met | Search "belief propagation": "1 result for “belief propagation”"; "The catalogue files it as sum-product algorithm." Search "BP": "1 result for “BP”". |
| R2 | Find it from my problem, without the method's name | Before | Partly met | Search with my sentence: "Nothing found for". Same for "syndrome decoding", "decoding", "decoder". Search "quantum error correction": "A correction for a quantum code". Also listed on `tree-problems`. |
| R3 | A plain statement of what it is | Before | Partly met | `m-sum-product`: "Each part of a network of linked unknowns keeps telling its neighbours what it now believes about them, until the beliefs settle." and "The steps". Also "No explanation is linked yet." `about`: "It does not explain methods". |
| R4 | Where it comes from and its other names | Before | Partly met | `m-sum-product`: "Also called belief propagation, in Artificial Intelligence. Sources write: BP; Pearl's belief propagation algorithm." No page gives an origin. |
| R5 | Whether it fits my problem | Before | Partly met | `m-sum-product`: "Problem: A correction for a quantum code"; "Works within limits."; "How common it is there: not stated." No conditions for use. |
| R6 | When it fails | Before | Partly met | `m-sum-product`: "Limit: On its own it does poorly on these codes, because many different errors look alike to it." Bethe link: "Both are exact only when the network has no loops." No more detail. |
| R7 | What I need before I can use it | Before | Not met | `m-sum-product`: "No packages are recorded yet." No inputs or background listed on any page opened. |
| R8 | What it costs | Before | Not met | No words on cost, speed or scaling on any page opened. |
| R9 | Alternatives and neighbours | Before | Partly met | `m-sum-product`: "How it is linked to other methods" (five methods). `p-decode-quantum-code`: "Methods recorded for it" lists only Sum-product algorithm. `about`: does not "rank them or say which to use." |
| R10 | Where to read next | Before | Met | `m-sum-product`: "Sources behind this page", three papers with title, authors, year, link. Not opened, so not confirmed. |
| R11 | Reasons to trust it | Before | Partly met | `home`: "Every claim here is unchecked." `about`: "The claims were drafted from sources by an AI model and no check has been run on them." Claim pages: source and section named; quote "Not printed here". No person named. |
| R12 | Works on a phone, fast | Before | Met (load time and back button not testable) | `home` picture: heading and search box on the first screen; no banner. Two taps to `m-sum-product`. Breadcrumb "Home / Method". |
| R13 | Words I can follow | Before | Partly met | Readable throughout. Unexplained: "BP+OSD", "Carried out by calculation", "short", "a borrowed tree of research fields". Plain stand-ins with no standard term: "unknowns", "scores", "bell curve". |
| A1 | Show the source's own words behind a claim | After | Not met | Claim pages: "Held in the claim file. Not printed here until a script has found them in the source." |
| A2 | Standard term beside each plain word | After | Not met | `m-sum-product` steps: "Draw the unknowns, and the scores that link them, as a network." No technical term given. |
| A3 | Explain or link what the method is combined with | After | Not met | `m-sum-product`: "Combined with, as the source writes it: BP+OSD". Search "OSD": "Nothing found for “OSD”". |
| A4 | Find my problem by my field's everyday words | After | Not met | Searches "decoding", "decoder", "syndrome decoding": "Nothing found". |
| A5 | Say which codes a limit applies to | After | Not met | `m-sum-product`: "does poorly on these codes". Problem named only as "A correction for a quantum code". |
| A6 | Say whether a short list means none exist or nobody looked | After | Met | `p-decode-quantum-code`: "Every other field is not looked at yet." `m-sum-product`: "a blank, not a finding". `m-max-product`: "It does not mean the method is unused." |
| A7 | Define the verdict words | After | Partly met | `p-decode-quantum-code`: "The word says how well it holds up: works, limits, short, or used when the source does not say." No definition of each word. |
| A8 | Say whether two pieces of evidence are independent | After | Not met | `c-sum-product-used-in--fields-31--decode-quantum-code`: "Unchecked, 1 source." above "Evidence 1 of 2" and "Evidence 2 of 2", same paper, both "Section I". |
| A9 | A person, or a way to report an error | After | Not met | `contribute`: "Contributing is not open yet." No name or contact on any page opened. |
| A10 | What my own field calls the method | After | Partly met | `m-sum-product` names only "in Artificial Intelligence". Claim page for the quantum use: "Name in the source: BP". |
| A11 | What to do when the steps do not finish | After | Not met | `m-sum-product` step 4: "Repeat until the messages stop changing." Nothing further. |

---

# 5. Things that looked broken or wrong

Nothing crashed. Every command returned a page. Every link I followed opened the page it named. The counts on the first screen (14 methods, 10 problems, 12 uses, 12 sources) matched what I later counted on the Tree and Sources pages.

The items below are things that looked wrong or misled me. I give what I did and what came back. I do not know the cause of any of them.

1. **Two pieces of evidence that print as the same thing.**
   Command: `node browser.js open c-bethe-approximation-agrees-with--sum-product`
   Came back: "Unchecked, 1 source." then "Evidence 1 of 2" and "Evidence 2 of 2". Every printed line is the same in both: Yedidia, Freeman, Weiss, 2004; "Where: Abstract"; "The source says this in words."; the same notice in place of the quote.
   Also: `node browser.js open c-sum-product-used-in--fields-31--decode-quantum-code` gave two pieces of evidence from the same paper and "Section I". The second is the first without the "Limit" line.

2. **Evidence that says no source says it, then gives the source's name for it.**
   Command: `node browser.js open c-sum-product-name--belief-propagation`
   Came back, under "Evidence 2 of 2": "No source says this in words. The steps in the source were compared with the steps on the method record." followed by "Name in the source: Pearl's belief propagation algorithm" and "Field in the source: artificial intelligence".

3. **Search ties "BP" to one field; the evidence pages do not.**
   Command: `node browser.js search "BP"`
   Came back: "“BP” is how a source writes its name in Artificial Intelligence."
   On `c-sum-product-name--belief-propagation`, the evidence with "Name in the source: BP" prints no field. On `c-sum-product-used-in--fields-31--decode-quantum-code`, a source filed under Physics and Astronomy also has "Name in the source: BP".

4. **A link that offers what the site cannot do.**
   Command: `node browser.js open m-sum-product`, then the link "Add to this page or flag an error", which is `node browser.js open contribute`
   Came back: "Contributing is not open yet." and "this copy cannot take a new use, a new name or an error report."

5. **The first screen invites a plain-words description; the search does not find one.**
   Command: `node browser.js open home` shows "or describe your problem in plain words."
   Command: `node browser.js search "decode a quantum error correcting code from syndrome measurements"`
   Came back: "Nothing found for “decode a quantum error correcting code from syndrome measurements”". The same page says "This search matches words; it does not understand meaning."
   Also nothing found for `search "syndrome decoding"`, `search "decoding"` and `search "decoder"`. The catalogue holds two decoding problems and a source titled "Decoding Across the Quantum LDPC Code Landscape".

6. **Grid page wording and count.**
   Command: `node browser.js open grids`
   Came back: "1 methods, 1 fields" and "1 methods, 1 fields, with 1 narrower problems". The page lists seven problems. The first screen says "10 problems". "A correction for a quantum code" is not in the list by name.

7. **Legend sample that reads like a result.**
   Command: `node browser.js open p-decode-quantum-code`
   Came back: a grid cell that says "limits", and below it a coloured box that says "works" beside the legend text. In the picture the "works" box has the same colour and shape as the cell. I read it as a second result at first. "short" in the legend is not explained.

8. **The Sp square changes colour between pages.**
   Commands: `node browser.js open home`, `node browser.js search "belief propagation"`, `node browser.js open m-sum-product`
   Came back (from the pictures): the Sp square is pink on the first screen, and a plain outline on the search results and at the top of its own page. The first screen says "A square with a colour has a recorded use".

9. **Breadcrumb leaves out a level.**
   Command: `node browser.js open p-decode-quantum-code`
   Came back: "Problems / Estimate / The message most likely sent". The Tree page puts "How likely each value of each unknown is" between Estimate and "The message most likely sent". Minor.

---

# 6. Pages opened

Commands, in the order I ran them, all from `/home/claude/work/catalogue_build`:

1. `node browser.js open home`
2. `node browser.js search "belief propagation"`
3. `node browser.js open m-sum-product`
4. `node browser.js open c-sum-product-used-in--fields-31--decode-quantum-code`
5. `node browser.js open p-decode-quantum-code`
6. `node browser.js search "decode a quantum error correcting code from syndrome measurements"`
7. `node browser.js search "quantum error correction"`
8. `node browser.js search "BP"`
9. `node browser.js search "syndrome decoding"`
10. `node browser.js search "decoding"`
11. `node browser.js search "decoder"`
12. `node browser.js open c-sum-product-name--belief-propagation`
13. `node browser.js open about`
14. `node browser.js open p-decode-noisy-message`
15. `node browser.js open c-sum-product-used-in--subfields-1705--decode-noisy-message`
16. `node browser.js open m-max-product`
17. `node browser.js open m-bethe-approximation`
18. `node browser.js open tree-problems`
19. `node browser.js open sources`
20. `node browser.js open f-fields-31`
21. `node browser.js open grids`
22. `node browser.js open contribute`
23. `node browser.js search "OSD"`
24. `node browser.js search "min-sum"`
25. `node browser.js open c-bethe-approximation-agrees-with--sum-product`

Outside links I would have tapped and did not open:

- `https://arxiv.org/abs/2005.07016` (Roffe, White, Burton, Campbell, 2020), from `m-sum-product` and from the quantum code claim page. To read the limit and "BP+OSD" in the source.
- `https://doi.org/10.1109/18.910572` (Kschischang, Frey, Loeliger, 2001), from `m-sum-product`. To learn the method.

Pictures I looked at: `home.png`, `search-belief-propagation.png`, `m-sum-product.png`, `c-sum-product-used-in--fields-31--decode-quantum-code.png`, `p-decode-quantum-code.png`, `search-decode-a-quantum-error-correcting-code-f.png`, `tree-problems.png`, all in `/home/claude/work/catalogue_shots/`.
