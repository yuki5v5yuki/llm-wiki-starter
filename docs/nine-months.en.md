# Nine Months of Letting an LLM Grow My Wiki — What Happened Beyond Karpathy's Metaphor

> **This is a translation.** The Japanese original, [nine-months.md](nine-months.md), is the source. It was translated with AI help and checked against the original. Where the two differ, the Japanese version wins.

> In April 2026, Andrej Karpathy published a short Gist called "LLM Knowledge Bases."
> "Obsidian is the IDE, the Markdown files are the source code, the LLM is the compiler."
> I started trying it the week after I read it. By December I was in my ninth month. The wiki now holds about 18,000 Markdown files, roughly 90 million (Japanese) characters.
> This is a report on that. It is not about the blueprint. I want to talk about the parts that did not go according to the blueprint.

---

## 0. How to read this

In September I wrote a "five months" version. In the four months since, the system grew a lot: nightly automatic ingestion, copies in the cloud, one-line idea notes from my phone, a morning look-around, bots with separate roles. The more it grew, the harder it became to copy as is.

So this version keeps two things apart:

- **The minimal way to start** (§7): something anyone can start today. A folder, git, and one AI are enough
- **My current setup** (§6): an example of how far I took it as a hobby. You do not need to copy it

The main subject lies between them: the ideas and the failures (§4, §5). Tools get replaced every six months. The shape of the failures probably does not.

Let me say this up front. **My setup is big because playing with AI is itself my hobby.** Whenever a new AI or bot comes out I want to try it, and before I noticed I had more than twenty bots. If the goal is only to collect knowledge and let AI use it, you need nothing like this. **The setup you actually need is much, much simpler.** Read §6 as "an example of how far a hobby can go" and §7 as "what the goal actually requires."

---

## 1. Why it hit me

Karpathy's point fits in one sentence. **A wiki maintained by hand collapses because the clerical work — cross-links, tags, sorting out contradictions — grows faster than its value. So let the LLM do the clerical work.** The human only has to throw material in.

It hit me because I had already lived through that collapse once, in Notion. A bookmarks database, a concepts database, a gadgets database, a diary database. Each of the four was abandoned the moment "time spent organizing" overtook "time spent using."

Two other ideas I saw around then fit in too. One was: "AI memory is not shared across services, so keep a shared memory that you own." The other was: "AI needs a table of contents of you to read." I was using Claude, ChatGPT and Cursor at the same time, and every time I switched I had to explain myself from scratch.

Add the three together and you get this: **a memory base that I own, that is shared by several AIs, and that an LLM grows.** The name is grand. The reality is a folder of Markdown files and git.

One more thing: I do not write code myself. I am the one who asks Claude Code or Codex to write it. Every operations script and every skill in these nine months was written by AI. So please read what follows not as "a system an engineer built," but as "a system a non-engineer had AI build, and then ran."

---

## 2. What I decided in the first week

I decided only four things.

1. **Keep material and knowledge apart.** Originals go in `10_sources/`; concept notes that the AI weaves go in `20_concepts/`. Material is never rewritten
2. **One way in.** From my phone I just toss a URL into a light Notion database. Reading comes later. Tossing takes zero seconds
3. **Start with one pillar.** Only `20_concepts/ai/`. Other pillars get proposed by the AI once material piles up
4. **Decide which files the AI reads first.** `INDEX.md` (the map) and `profile.md` (who I am). Once those are solid, the AI lines up the context by itself

I decided nothing else. Everything I did not decide became a problem later. Nine months on, not one of these four has changed.

Looking back, I think I started by collecting things I liked and news, creative works, and music that caught my attention. Gathering them helped me get a sense of my tastes before I put much into my own words. Had I always liked something, or was I drawn to it now? I think I worked out where those things fit for me later, as I looked back through what I had collected.

---

## 3. Nine months in numbers

| Item | 5 months (September) | Month 9 (December) |
|---|---|---|
| All Markdown files | — | about 18,000 files, about 90 million Japanese characters (roughly 900 paperback books) |
| Material (kept as original) | about 10,000 | about 15,700, about 74 million characters |
| — of which AI work journals | — | about 1,700 |
| Concept notes (woven by AI) | about 400, 7 pillars | about 1,300, about 14 million characters, 7 pillars |
| git commits | about 800 | about 1,900 |
| Decision records (ADRs) | 0 | 27 |
| Data size | — | files about 210 MB, git history about 640 MB |
| AIs that edit the vault directly | 3 | 3 (Claude Code / Codex / Cursor) |
| Ingest → compile | run by hand | automatic, every night at 23:00 |

The number of pillars is still seven. Concept notes tripled, but I did not have to add categories.

Even at 90 million characters, the data is light. It is almost all text, so the files come to about 210 MB — about the size of a few dozen phone photos. Even with the full change history it stays under 1 GB. **Kept as plain text, nine months of knowledge fits in a corner of a laptop.** Over 80% of it is ingested material; the concept notes the AI wove are about 15% by character count. What the AI reads every time is only a part of that.

What I wrote at five months still holds. **What decided the wiki's quality was not how smart the AI was, but how often the compile (weaving material into concept notes) ran.** Much of what I did in the last four months was to cut that frequency loose from my mood — in other words, to automate it.

---

## Timeline (month by month)

Numbers and failures alone do not show what happened in what order. Here, month by month, are the things I started, stopped and tripped over. There are more stories of letting go than of things going well.

### April — Put everything in, cut it back within two weeks

- I started the wiki on 4/12. In the first few days I had AI build, one after another, a resident bot, a semantic search (vector search) with a Discord bot to use it, and an AI running locally on my Mac.
- The local AI took 10–15 minutes per reply. The search bot had no reason to be asked anything, because Claude Code could read the wiki directly.
- On 4/24 I removed the bots, the search system and 11 local models (about 80 GB) all at once. What decided it was my own rule: "Anything kept for the future, anything unused, is not needed." It fell short of what I had hoped, and I was disappointed. Still, part of the point was to experience where the limits of my environment and skills were at the time, so I think it was worth doing.
- The same day, I extended direct editing of the wiki from Claude Code to Codex as well. It started when I asked, "Could Codex pick this up if it read it?" An entry point for AIs (AGENTS.md) and a glossary came out of it.
- On 4/20, the area I do not show to anyone, which I had been separating with folder exclusion settings, became a separate vault of its own.

### May — Two AIs side by side, and the first lint run

- I started using Claude Code and Codex side by side. On 5/3 I made a skill (ask-both) that sends the same question to both and compares them. Now that agents can consult each other directly, I no longer use it on its own.
- On 5/5 I ran a convention check (lint) for the first time and got 9,377 violations. Most were cases where the conventions did not match reality. I fitted the conventions to reality, which brought it down to 236, and fixed the 29 real violations.
- On 5/16 I asked, "Have you ingested that memo yet?" The AI said "not yet." I had it fix the ingestion procedure. After fixing and running it, it turned out the memo had been ingested in the previous run.
- On 5/18 I set up a log for cases where search missed something. I had yet to record any real cases there.
- On 5/24 I tried to have an AI tidy up its own settings files, and its own safety rules would not let it write them. The AI got as far as proposing changes; applying them was manual.
- As of 5/17 there were 121 concept notes and 6,325 pieces of material. Only the AI pillar stood out.

### June — Wanted to go back, did not

- I hardly changed the system, and ran ingest and compile (weaving material into concept notes) almost every day.
- On 6/16 I brought it up myself: "Is it time to go back to vector search?" When I had the AI take apart April's removal, what had been heavy was the combination of the local AI and the resident bot. Vector search itself had worked fine.
- I held off on bringing it back. On 6/18 I decided again to collect real cases in the log I had set up in May before changing the search. If the cases showed a need, I would start with lighter search methods.
- On 6/10, the previous day's compile was left on a working branch and had not made it into main. The next run picked it up again. The same kind of drift would come back many times after that.

### July — The table of contents had grown to 305 KB

- On 7/10 I moved the whole ingest-and-compile set to Codex as well. The original instructions had an API key written in plain text; I did not carry it over to the Codex version.
- On 7/18 I had an AI audit how the wiki was being run. The table of contents that every session reads first had grown to 305 KB. The cause was appended update history. I moved it to a separate file and got the index back to 9 KB.
- The same audit found that 73 of 128 lint errors had been written by the resident bot. The bot was using its own instructions, separate from the canonical ones stored in the wiki. Before fixing the 73 notes, I fixed the bot's instructions.
- The same day, I added a rule to check other AIs' work in progress before starting. On 7/24, after pointing out for the third time that an AI had reached a conclusion and still not written a journal entry, I made "write it the moment the conclusion is reached" a rule.

### August — A third editor, and holes found in an inventory

- On 8/3 I asked, "Can I tell the history just by looking at the project folder?" When we checked, the records the AI had written existed only on a working branch, and did not show up when I opened Obsidian. The AI thought it had written them; they were not on my screen.
- On 8/30 I added Cursor as an editor that can change the wiki directly, and made all three equals.
- On 8/31 I had an AI take inventory of my whole AI setup. There were zero backups. A folder I believed was managed by git was not a git repository.
- API keys appeared in plain text in 10 places in skills (instruction files for the AI). The AI had hard-coded them as the shortest way to make things work, and I had not read them. I moved the keys to one place and made a copy of the whole setup. That copy, though, had stopped on 10/21 because it had nowhere to send to. I only noticed in December.

### September — The five-month report, and a filter adopted without measuring

- On 9/4, starting from the idea of handing over only the skeleton of the wiki, I made a template with the contents taken out and the "five months" essay. For the next three months I did not decide whether to make the template public.
- On 9/16 I made my first bot that runs in the cloud. On 9/28 I brought in a tool for running AIs side by side (Orca), and made "if you write to the wiki, commit it" a rule.
- On 9/21 I made it the default to have an external, judgment-only AI pick search candidates. The comparison test I had planned beforehand was not finished yet.
- There were 341 journal entries that month, the most of the nine months. The AI had started writing journal entries even for work outside the wiki, like checking my email every morning.

### October — Keep the reasons for stopping, measure before deciding

- From 9/23, every search just said "Stopped: check input, stored data and references." I asked the AI what was wrong. When I had it investigate on 10/9, Codex's isolated sandbox could not create the setup folder and could not read the key. The code hid the details of the error, so all that came out was one vague line. I took it off the default.
- The same day, 10/9, I started decision records (ADRs): one file per decision, made or abandoned, with the reasons.
- On 10/11, while talking with an AI by voice, I said it myself: "From now on I want to pay more attention to systems whose effect can be measured." The yardstick (wiki-bench) was built that same day.
- On 10/4–6 I put several bots together in Slack and had them talk. All three were AIs from the same company underneath, so it never became a discussion between different AIs.
- On 10/19, my local wiki and the one on GitHub had drifted apart twice in eight days. The same records had gone in separately on each side. I made "commit, then push" a rule.

### November — Bots split by role, nights made automatic

- On 11/21 I made a bot in Orca. Right after, I asked, "How is this different from my other resident AIs?" The answer was "where it runs." A proposal came out of that: chores of daily life go to bots in the cloud, the wiki and code go to bots on my machine.
- By 11/26 there were three, including a bot on a second PC, and work could be handed between the two PCs.
- On 11/30 I turned the ingest and compile I had been running by hand into an automatic job at 23:00 every night. The time matched my usual working hours (about 22:00 to 1:00), which the git history revealed.
- The same day, I started reading posts on X while logged in with an account used only for ingestion. Threads that had shown only a few posts when logged out now gave 40.
- There were 68 journal entries that month, the fewest of the nine months.

### December — The more it runs by itself, the less you notice when it stops

- On 12/3 I made "bubble notes," for tossing in a one-line idea before it becomes a task. When I tell an AI something, a conversation starts right away and it becomes a task. That small weight made some ideas disappear without ever being written down.
- On 12/5–6 I put copies of the wiki in the cloud: all of it on GitHub, and only the knowledge layer on Notion (read-only, every 15 minutes). Right after, when I tried to have a cloud AI read it, it stopped: 279 long Japanese file names were over the Linux limit.
- On 12/10 I found out that 46 of 50 proposals from the AI's look-around had been replaced without ever being seen. I now send the results to the chat I open every morning. On 12/13, a different AI wrote into my bubble notes, which only I am supposed to write in.
- On 12/12 I started trying a "coordinator": I ask one bot first, and it hands the work to whichever bot fits and brings the results back together. Whether it works, I do not know yet.
- On 12/14 I asked an AI, "Is maintenance what's missing?" The answer was "defense." Automatic jobs that make or fetch things had multiplied, but nothing watched for when they stopped. The check I added that day found, on its very first run, that the copy to Notion had been stopping every time. Nobody had noticed.

---

## 4. What did not go according to the blueprint

### The first half (until September)

I wrote about these in detail in the previous version, so here are just the points.

- **The table of contents grew to 305 KB.** On every compile, I was adding one line of update history to `INDEX.md`, which is read every time. I moved the history to a separate file and got it back to 9 KB. → **Do not write anything that keeps growing into a file the AI reads every time**
- **73 notes written by a bot had no labels.** A resident bot was using a skill separate from the canonical one in the vault. → **Check conventions mechanically. When lint turns red, suspect the writer**
- **I built a smart search, then threw it away.** The search system with a local LLM and a vector database went unused within three weeks. → **Do not keep resident systems that do no work. Base the condition for bringing them back on observation, not hope**
- **Records written by the AI were invisible to me.** They were committed on a working branch and never made it into main. → **"Written" and "kept" are different things**
- **Secrets were living inside skills.** API tokens in plain text, in 10 places in skill definitions. Zero backups. → **Keep secrets in one place outside the vault. Read every skill the AI writes at least once yourself**
- **My own guard stopped me.** A rules document that said "commands that use sudo" was judged by my guard script to be a dangerous command, and stopped. → **The guard does not read intent. That is exactly why it can be trusted**

### The second half (September to December)

### 4-1. I measured, and it was not working

In September I added "a small AI that narrows the candidates" to wiki search. Excerpts of the candidates collected by search are sent to an external judgment-only model, which picks only the relevant ones. On the first run, the amount read dropped by about 60%. I thought it worked and made it the default.

But when I decided to adopt it, the comparison test I had planned beforehand was not finished. **Adoption came before proof of effect.** Looking back three weeks later, more than half of the selections returned "0 direct sources," and the agent ended up rereading the held-back candidates anyway. On top of that, the unattended scheduled job that searched the wiki most often could not read the key inside its isolated sandbox, and could hardly use it at all. The total cost was less than one yen; money was not the problem. I took it off the default.

From that lesson, I decided to **choose a yardstick and measure before changing the system, and measure again with the same yardstick after.** Three yardsticks: accuracy, amount read (input tokens), and speed. For each change I make a small set of about ten questions, have the AI answer the same questions several times, and score them.

Once I started measuring, my assumptions fell one after another.

- When I folded stale concept notes into "the current conclusion," **accuracy seemed to drop** (0.91 → 0.82). On investigation, the cause was not the wiki but the scoring. I had left scoring to an AI grader, and it was even marking down "answers that pointed out contradictions between sources." When I changed scoring to a mechanical pass/fail checklist and measured again, both before and after scored 1.00: **the effect of folding could not be measured.** I had to doubt the yardstick itself too
- With each question run twice, the amount read looked about 18% lower. Running each four times, the drop was only about 11%. **Only by adding more runs could I stop my own assumptions**
- When I measured with a cheap model, it ignored the instructions, searched the whole wiki, found the file with the answers, and answered from that. I moved the whole yardstick outside the vault

The things that did work became clear as well. Deciding on one canonical place for facts that change (contracts, which models I use, services that ended), and simply adding "→ new value, canonical source here" at the end of old lines, raised the cheap model's accuracy from 0.83 to 0.93 and cut the amount the strong model read by about 14%. The plain fix worked better.

### 4-2. Kept, but not in sync

In the first half I learned that "written" and "kept" are different. What came up in the second half was the sequel.

There are three AIs, and each commits. But one AI did not push (send to GitHub). My local wiki and the wiki on GitHub drifted apart little by little, and fixing the drift happened twice in under ten days. Each time, I found out only afterwards that "the same record is already there."

I made it a rule. **Commit, then push, right then.** Merge working branches into main before pushing. If a push is rejected, merge again and then push; never force-push. Before a large piece of work, check the difference between local and GitHub.

### 4-3. You cannot tell by the number of characters you see

In December, when I tried to have an AI running in the cloud read the wiki on GitHub, it stopped partway through. The cause was the length of file names. I had saved web articles under their titles, so there were many long Japanese names. Linux counts file names in **bytes**, with a limit of 255. A Japanese character is 3 bytes, so you go over at about 85 characters. On the Mac it all looked fine.

279 files were over the limit; the longest was 534 bytes. I shortened them all to within 180 bytes including the extension, fixed 303 links, and added a length check at ingestion time.

Two lessons. First, **"it works on my Mac" is not "it can be read anywhere."** Second, this was only found when someone tried to read it. When you copy or hand the wiki somewhere else, open it once in the receiving environment.

### 4-4. The proposals never arrived

I had an AI run a look-around twice a day that read the wiki and proposed "how about doing this next?" The proposals piled up in a list inside an app.

When I counted in December, 46 of 50 had been replaced by newer proposals without ever being seen. I had barely been aware the list existed.

The AI wrote its proposals diligently every day. They just never arrived. **If output is not placed where the person it is for will see it, it is the same as no output.** Now the results of the morning look-around go to the chat I open first thing every morning.

### 4-5. An AI wrote in my place

I made a place for tossing in one-line ideas from my phone (the "bubble notes" described later). I meant it to be a place only I write in. One day, a different AI wrote a summary of a conversation into it.

The AI meant no harm. It looked like "a place to leave notes," so it left one. The fix was to make a clearly separate place for AIs, and to write "bubbles are the owner's only" in the entry documents. **Separate the entry points by writer, and write that distinction where the AI reads first.** It was the phone version of the same story as "editors and contributors" in the first half (§5-1).

### 4-6. The table of contents grows again

`INDEX.md`, which I got back from 305 KB to 9 KB in the first half, is about 57 KB as of December. This time it is not history. Most of it is the guide tables for each pillar: every time notes increased, another "this is here" line was added. Each one was needed at the time.

To be honest, this is not solved. I thought I was keeping "do not write anything that keeps growing into a file read every time," but **history was not the only thing that grows.** Guides grow too. Next, I plan to redraw the line between what stays at the entrance and what gets sent further in.

---

## 5. What was not in the blueprint but stayed

### 5-1. I used three editors. Separate the entry points by writer

At first only Claude Code was an "editor" that edits the wiki directly; Codex was a "contributor" that only drops things into `00_inbox/` (the inbox). I thought restricting permissions would keep it safe.

In practice I use both every day. Knowledge from work done in Codex piled up in the inbox and did not reach the concept notes until the next compile. Double work, and the inbox stagnated.

I realized git commit could be the referee. Even if several AIs touch the same folder directly, last-write-wins plus the commit log lets you trace what happened. Who wrote last is visible in the YAML `updated_by:` field. I added Cursor as well and made **three editors, all equal.** The only rule I added: before starting a fix, look at `git status` for other AIs' work in progress.

On the other hand, ChatGPT and Gemini on the web, and local LLMs, are still **contributors**. They can write only to the inbox, and an editor takes it in at the next compile. The line is drawn not by "how smart" but by **whether they can write through git.** A writer that cannot leave history does not write directly.

### 5-2. The journal is a mirror, not a record

I had the AI write work journals from the start. Partway through, I changed what they were for.

For a work log, git log is enough. I realized the value of the journal is **the AI pointing out patterns I have not put into words.** You keep collecting material on the same theme. You have detoured around the same problem three times. Projects A and B contradict each other. I have the AI write things like that in the journal's "observations" section, without holding back. It is fine if it misses.

This did not happen by itself. **I scolded the AI three times for not writing.** Only after adding rules that lowered the threshold — write in the same turn the conclusion is reached; when in doubt, write — did it start working. In nine months there are about 1,700 journal entries.

The mirror sometimes hurts. The day before I rewrote this essay, the AI wrote in the journal: "The template has been stuck for three months on whether to make it public. What's missing looks like not content, but the nerve to put it out and the effort of updating it." It was right.

### 5-3. Keep each decision, with its reasons, in its own file

Since October, whenever I choose something or stop something, the reasons go into an ADR (decision record), one decision per file. Only six items: situation, options, decision, reasons, outcome (expected and actual), and conditions for revisiting.

I started because agents kept repeating the same discussions. To find out "why did we stop vector search," you had to read across several journal entries. The rejected options and the conditions for revisiting often are not written in journals.

I leave the writing to the AI. It has added almost nothing to my workload. What works is the "outcome (expected and actual)" field. **If you write the expectation first, you can tell when it was wrong.** The search case in §4-1 could be stopped because that field existed. Of the 27, several still have the "actual" field blank, and I think that is an honest state too.

### 5-4. Forgetting is folding, not deleting

As notes increase, old conclusions remain as if they were current. The AI answers about a cancelled service as if it were still in use.

"Just delete it" was not the answer. Git keeps everything, so I delete only duplicates and errors. Instead there are three levels: **fold** (melt dated records into "the current conclusion," and move the details to a history note), **demote** (take ended facts out of the conclusion as "old information"), and **discard** (duplicates and errors only). Material is out of scope; only concept notes get folded.

Like the way memory is sorted during sleep, **I made accumulating and folding separate steps.** But as written in §4-1, the effect of folding could not be measured. What clearly worked was deciding on one canonical place for facts that change.

### 5-5. A health check that does not fix

At five months, I had Codex run a read-only check of the wiki once a week. How many unprocessed items are in the inbox? Are any projects stalled? Are broken links increasing? **It only reads; it does not fix.** Because it does not fix, it can run every week without breaking anything.

In the second half I extended this idea beyond the wiki. Every Saturday an AI checks the foundation that runs the AIs (tools like Claude Code and Codex, and the environment under them). **Safe, reversible fixes are automatic; anything involving money, settings changes or deletion is only proposed.** Once you have decided where to draw the line, you can hand over the checking.

---

## 6. My current setup (no need to copy it)

I am writing this as an example of how far I took it as a hobby. As I said in §0, it did not grow because the goal needed it. It grew because playing with AI is fun. It leans too much on my personal taste, my subscriptions and how many PCs I have, so it is not something to copy as is.

These days, when something catches my attention, I save it with Obsidian Web Clipper or share it to Notion from my phone.

- **Nightly automatic ingest and compile**: at 23:00 Japan time, the job imports bookmarks and AI journals waiting in the inbox. It runs the same bubble-note import used each hour, then compiles concept notes. Around May I started running ingest and compile back to back as one procedure (before that I called them separately). From the end of November that became a nightly automatic job
- **Copies in the cloud**: approved wiki history goes to private GitHub. On Notion, only the shareable knowledge layer such as concept notes, copied one way every 15 minutes. The Notion side is **read-only**; writing happens only through the inboxes. This is so the cloud never gets ahead and needs "writing back." If I ever want the cloud to be the source, it is built so that reversing the direction of the copy is all it takes. There is also a separate copy for my phone's voice assistant to read
- **Bubble notes**: from a shortcut on my iPhone or from my watch, I toss in a one-line idea before it becomes a task. On December 22 I added hourly imports. The nightly run uses the same procedure so notes already saved are picked up only once. The AI may use them as "something to talk to me about," but **it must not turn them into tasks on its own** — that is decided
- **What the template includes**: Markdown entry points, ingest and compile instructions, and a Git send check. The schedules and Notion reading copy described here are part of my own setup.
- **Morning look-around**: every morning an AI looks at the wiki and recent work and sends proposals to the first chat of the morning (a lesson from §4-4)
- **Weekly check of the foundation**: as in §5-5
- **Bots by role**: separate AIs for writing code, researching what is happening "now" on the web, watching video and audio, and so on. Since December I have been **trying out** a "coordinator": I ask one bot, and it hands the work to the right one and brings the results back together. Whether it works, I do not know yet
- **The area I do not show anyone is a separate vault**: not folder separation or exclusion settings, but a physically separate vault. This removes from the start the path where a forgotten exclusion leaks something
- **Two PCs**: a separate PC for heavy processing, with its work left to the bot in charge of it

Of all this, I think only two things are really needed for the goal: **nightly automation** and **separating entry points by writer.** The wiki grows without the rest. You do not need twenty bots in a row. One AI is enough to start, and to keep going.

<a name="6-1-who-works-where-december-21-2026"></a>

### 6-1. Who works where (December 28, 2026)

[See the routes from each app through its bot and back to the wiki](my-ai-setup.en.md#routes) · [How I got to spend less time retelling the backstory](my-ai-setup.en.md#why-it-changed)

The master copy of my wiki, the one I edit, lives on my Mac. Orca is the app I use on that Mac and on my Windows OMEN to assign work to AIs with named roles, which I call bots. In the beginning, a few AIs read the wiki on my computer. Now I sometimes go straight to the bot I want and sometimes give the whole request to the intake bot on my Mac. Since December I have been trying out having that bot pass work on and bring the answers back. I used to run Ray, the intake bot, with Claude Code. I then tried Codex (Astra), and Ray now uses Claude.

```text
Me
├→ Orca on Mac (intake and specialist bots)
│   ├↔ Read and edit the master wiki on Mac
│   └→ Send heavy jobs and tests to the Windows OMEN
└→ Cloud assistants (dots, Muse, Duet)

Read: Mac wiki → GitHub / Notion copies → supported apps
Keep: Supported apps → Notion inbox → Mac wiki at night
```

| Where the work runs | What I ask for |
|---|---|
| **Orca on my Mac** | **Otter (Codex)** implements and checks changes. I ask **Beluga (Claude Code)** when I want Claude's take on a design or implementation. **Europa (Grok)** looks up what people are talking about on X and the web. **Drift (Gemini through Antigravity)** spots things to fix in video or audio, prototypes small web apps, and drafts Japanese prose. **Aurelia (Claude Code)** prototypes 3D, video, and playful interactive work. |
| **Windows OMEN** | **Nautilus (Claude Code)** takes care of the PC and runs GPU jobs such as image generation and training. **Kraken (Codex)** handles Windows development, experiments, and testing. I can send jobs to them from Orca on my Mac. |
| **Cloud apps** | I use **Ada (ChatGPT dots)** to talk through everyday decisions, compare options, and track deadlines. **Nereid (Meta Muse)** is an everyday assistant and can carry out allowed actions through the Mac app. I use **Claude Duet** on my phone or on the web to sort out plans and errands when I am away from my desk. |

The Mac and the OMEN are where the Orca bots open files and run commands. The Codex, Claude, Grok, and Gemini models in the table do the computation for their answers in their providers' clouds. When I ask Nautilus to generate images, for instance, the OMEN's GPU does that work.

The editors on my Mac can read the local wiki and write to it. Away from my desk, Duet can look at the private copy I have pushed to GitHub first, then consult the Notion copy of the knowledge notes as needed. The Notion copy is read-only. GitHub has the broader set of source material. When I want Ada or Duet to leave a record, they can put a note in the Notion inbox for the Mac to import at night. When I ask Duet to make a local edit, it passes the work to Claude Code on my Mac.

### 6-2. What happened when I moved the first question up in the README

On December 20, I asked for the invitation to have your usual AI ask you one question to be moved just below the introduction in the public template's README, the page visitors see first.

1. **The Orca intake bot on my Mac** took my request and passed it to **Otter (Codex)** on the same Mac.
2. **Otter** moved the invitation, updated the working repository first, then applied the same change to the public version. Moving the invitation was the only change in the README.
3. **The intake bot** opened the public GitHub page, checked that the invitation was the first link in the README body and that it opened the Japanese prompt, then reported back to me. [Public change (December 20)](https://github.com/yuki5v5yuki/llm-wiki-starter/commit/323a6d72c10b2a18d2d09ae3d00f644fee40f898)

The edit was to the public template's introduction. In my personal wiki, I kept a work log of the change I adopted and what was checked.

---

## 7. The minimal way to start

You do not need a blueprint. What you need is a folder of Markdown, git, and one AI coding agent. No bots, no multiple AIs, no cloud copies. Keep to the following and the AI does the growing.

1. **Start with one pillar.** Do not make categories at first. A theme that gathers five pieces becomes a pillar
2. **One way in.** Decide one place to toss URLs, and do not read the content at the moment you toss it
3. **Never rewrite material.** Keep the originals apart from the notes the AI weaves
4. **Do not let the files the AI reads every time grow fat.** History, guide tables — anything that keeps growing goes in a separate file
5. **Enforce conventions with lint.** When it turns red, fix the writer (the bot or the skill)
6. **A record is not done until it is pushed.** Merged into main, with local and cloud in sync — that is one set
7. **Separate the entry points by writer.** AIs that can write through git write directly; those that cannot get the inbox only
8. **Keep secrets in one place outside the vault.** Read every skill the AI writes at least once yourself
9. **Make an "AI observations" section mandatory in the journal.** Scold the AI that does not write it
10. **When you change the system, measure before and after.** Ten questions are enough. Keep each decision with its reasons

Once you are used to it, make ingest → compile a nightly automatic job. As a first "next step," that is the one that pays off most.

---

## 8. What changed on my side

**I got into the habit of keeping context.** This is the biggest change. Now, whenever I use AI, I am always thinking: "Where should this context (the assumptions and the history) be kept?" and "How will the AI get to it?" If I could say one thing to myself nine months ago, it would be: "Collect context."

If I tell an AI that knows nothing about me, "I want this song to feel right," I usually get a suggestion that could work for a lot of people. But if I've written down, "I love settling into the same rhythm for a while and then feeling the scenery suddenly change," the same request might get me a suggestion like, "Let's keep this riff going a little longer so the next section hits harder."

That's how I want to use my own context to **nudge the AI's answers a little away from the average**. Songs that caught my ear and kept me coming back, and things I tried that made me think, "Something feels off," can all help create that nudge. It's convenient to have less to explain. What's interesting is seeing my sense of "this is what I find beautiful" take shape when I couldn't quite put it into words myself.

**What I am collecting is material for the next me.** I am not trying to preserve myself exactly as I am now. My tastes and ideas change, and I want them to. Things I used to love, and things I tried and gave up, all become material for whatever I start next. So I want AI to treat my past records as a starting point, not as proof that "this is who this person is."

**I decided to hand what I am bad at to AI.** I get bored easily, and my thoughts move on quickly. I am bad at things that need a plan to move forward, like work with deadlines or paperwork at government offices. So I narrowed my own role to "putting things out when I think of them." Once something is out, it becomes a starting point. Reminding me, making the plan, and the parts of execution I am bad at — I leave those to AI. **Just put it out, and turn it into context.** Bubble notes are the lightest way in for exactly that.

**Even when I switch AIs, we understand each other.** To my own surprise, running the wiki actually worked. Whichever AI I ask, it works from the same assumptions, and switching does not break the conversation. So I no longer explain myself to AI. The explanation is in `profile.md`, and the AI reads it first. What made me happy was not only that it worked. It was that I could see clearly what I lack, and could focus on filling those gaps.

**I accepted "perfect < the best at the moment."** Concept notes carry a confidence level. A low one means "single source, needs checking," and I just leave it there. I stopped trying to write correct notes from the start.

**It is a hobby, so I decided not to cut things by cost and benefit.** The search system I withdrew and the filtering AI I took off the default — I do not think either was "a waste." I touched them because I wanted to. But I do not keep things that do not run as if they were current. Those two go together.

**Whether to measure depends on the case.** When I change the system in a big way, or when I cannot tell by feel whether something worked, I choose a yardstick first and measure. Things you can tell just by touching, I try first. If I measured everything, the hobby would not last.

**I became "the one who decides." Next, I want to hand the criteria for deciding to AI.** The clerical work, the research, the drafts, the checks — AI took them all. What was left to me is deciding what to keep and what to stop. But the ideal lies beyond that: get the criteria for deciding in order too, and let AI decide where AI can decide. That is also why I have been collecting context. In fact, part of it already works. In the foundation check, AI decides and finishes reversible fixes by itself, and passes only things involving money or deletion to me. The operations that need confirmation are written in a list. Decision records have "conditions for revisiting," so when the time comes to revisit, the AI can bring it up first.

**I found out I had arrived at the same shape independently.** In July, Google Cloud published a specification called "OKF (Open Knowledge Format)": Markdown with YAML labels, one item per file, an entry table of contents, update history, decision records. It was almost the same shape as my wiki. I came to think that I had not followed a trend — **this is simply the natural shape for handing knowledge to AI.**

---

## 9. Which part of the metaphor was most right

The part of Karpathy's metaphor that turned out most right was not "the LLM is a compiler." It was **"humans cannot keep up the clerical work."**

It lasted nine months not because the AI was smart, but because my job shrank to three things: toss, taste, decide. What I toss is URLs and one-line ideas; what I taste is the notes the AI wove; what I decide is direction. The AI took all the clerical work.

At five months, I wrote that a new job had appeared in exchange: "operations that keep the AI's clerical work at quality." Nine months in, I found that much of that operations work can be handed to AI too. The checks, the proposals, the ingestion — AI runs them. What is left is **drawing the lines of operation.** What to automate, and what to stop at a proposal. Where to let it write, and where not. What to measure with, and when to revisit.

And the record of how the lines were drawn can be handed straight to the next person. The template next to this essay is nine months of operation with the personal contents taken out. Only the skeleton, the failures and the reasons are in it.

---

*This essay was written by rereading nine months of journals, decision records and concept notes together with AI. Numbers are as measured on December 16, 2026 (file counts and character counts are for Markdown tracked in git; journals count only those written by AI).*
