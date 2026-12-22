# Where I go to ask each AI for help

As of December 21, 2026. My Mac is my everyday desk, and I send heavier jobs to my Windows OMEN. I also talk to assistants from my phone when I am out. The app I open and the computer that does the work can be different. Fuchikoma in Slack lives on my Mac, while Ada in the same Slack runs in the cloud.

[Back to section 6 of Nine Months](nine-months.en.md#6-my-current-setup-no-need-to-copy-it) · [日本語の正本](my-ai-setup.md)

<a id="routes"></a>

## From the app I open to the record I keep

Follow the arrows for the app, the bot, what runs it, what it can read or leave behind, and the model it uses.

```text
Me
├ Orca chat on Mac → Ray, or ask a specialist directly
│  ├ Ray → Orca on Mac → read/edit master wiki → Codex / Astra (trial)
│  ├ Otter → Orca on Mac → project files and changes → Codex
│  ├ Beluga / Aurelia → Orca on Mac → designs and prototypes → Claude
│  ├ Europa → Orca on Mac → X and web, reports back → Grok
│  ├ Drift → Orca on Mac → video, audio, prototypes → Gemini
│  └ Ray can send work to Orca on Windows
│     ├ Nautilus → reads local inputs, returns outputs → Claude
│     │  └ The OMEN GPU generates the audio or images
│     └ Kraken → Windows files, development and testing → Codex
│        └ Replied to the Mac; a development job is a separate step
├ Slack → Fuchikoma → OpenClaw on Mac → Claude
│  └ Reads allowed parts of master wiki; replies in chat
├ Slack / Telegram / Hermes Mobile
│  └ Tachikoma → Hermes Agent on Mac → GPT-6.1 Sol
│     └ Reads own memory and allowed wiki; keeps chats and own memory
│        Explicit requests to save notes go to the Mac wiki inbox
├ ChatGPT / Slack → Ada → dots in the cloud → GPT family
│  └ Reads chats and connected sources; leaves notes in Notion inbox
├ Muse → Nereid → Meta cloud → Muse family
│  └ Can also read permitted material through the Mac app
│     Keeps the chat; I hand wiki edits to an editor on the Mac
├ Phone / web → Claude Duet → Anthropic cloud → Claude
│  └ Reads GitHub wiki, then Notion copy as needed
│     Leaves notes in Notion inbox or asks Claude Code on Mac to edit
└ Grok Bot app → Delamain → Grok Bot in the cloud
   └ Reads GitHub wiki; leaves notes in Notion inbox
      → The service picks a model for the job

Mac wiki inbox → editor imports it → master wiki on Mac
Master wiki on Mac → private GitHub and read-only Notion copies
Notion inbox → bubble notes hourly and nightly, AI journals nightly → master wiki on Mac
```

Orca, OpenClaw, and Hermes run tools and open files. Claude, Codex, Grok, and Gemini are the models behind the bots' answers. In this setup the providers' clouds do that computation. When Nautilus makes audio, Claude directs the job and the audio model runs on the OMEN's GPU.

There are two routes back to the wiki. An editor on my Mac can edit the master copy. The same procedure imports bubble notes hourly and during the nightly run, and skips notes already saved. AI journals are imported during the nightly run that starts at 23:00 Japan time. Notion's separate reading copy updates every 15 minutes. I also keep an iCloud reading copy for my voice assistant. Outputs such as audio files or code have their own homes. I use the wiki work log to keep the decisions and the story of what happened.

## Who I ask by name

| Bots | What I ask them to do |
|---|---|
| Ray, Otter, Beluga | Ray organizes the wiki and coordinates work. I ask Otter to implement things and Beluga when I want Claude's eyes on a design or a change. |
| Europa, Drift, Aurelia | Europa looks up what is happening on X and the web. Drift (Antigravity) spots fixes in video or audio, prototypes small web apps, and drafts Japanese. Aurelia prototypes 3D, video, and playful interactions. |
| Nautilus, Kraken | Nautilus looks after the PC and generates things such as images and music. Kraken handles Windows development and testing. I confirmed Kraken could answer a question from the Mac on December 20. |
| Fuchikoma, Tachikoma | Fuchikoma spots things I might be interested in and talks with me in Slack. Tachikoma is also someone I talk to about hobbies. In December I confirmed I could connect through Hermes Mobile on my phone. |
| Ada, Nereid, Claude Duet, Delamain | Ada compares options and tracks deadlines. Nereid is for everyday conversations. I use Duet to refer to the wiki while organizing plans and errands away from the desk. Delamain is the entry point that hands work out inside Grok Bot. |

## From Discord to Slack to Orca

In April I put several bots in Discord. The small local models could take a long time to answer, and the old Tachikoma and Uchikoma were retired that month. Today's Tachikoma is a different bot I started later with Hermes. I also shut down the Discord edition of Fuchikoma in October and rebuilt it in Slack.

When I put Ada, Fuchikoma, and Tachikoma together in Slack in October, all three used GPT-family models. Fuchikoma uses Claude now. In November I connected Orca on the Mac and the OMEN. In December I began trying out having Ray call specialists with different models and bring back their results. I still use Slack too.

The December 16 diagram counted nine Orca bots. On the 21st I found nine registered on the Mac and two on the OMEN. Beluga and Kraken were the additions. The diagram shows the representative ones. Ray is trying Codex (Astra) after using Claude Code. Drift is also part of my trial to see whether to keep Google AI Pro. My next ChatGPT and Claude plans are still under consideration, so I treat today's model choices and future subscriptions separately.

<a id="why-it-changed"></a>

## How I got to spend less time retelling the backstory

In [section 8 of Nine Months](nine-months.en.md#8-what-changed-on-my-side), I wrote about what I noticed when switching AIs: we could pick up the conversation from the background in the wiki. I learned what to save, who should read it next, and where I still needed to make a decision by seeing where things broke.

| When | What went wrong and what changed | What I can skip and what I decide |
|---|---|---|
| July 24 | We reached a conclusion in a chat and no journal entry was written. The third time I pointed out a missing entry, I made a rule to write the journal as soon as we reached a conclusion. [How the journal changed](nine-months.en.md#5-2-the-journal-is-a-mirror-not-a-record) | If the entry is there, I can send the next AI to the journal instead of reconstructing the chat. I still check that the record matches my decision when it matters. |
| November 27 | During a shopping conversation, the AI found a candidate on the list of things I had marked as still to buy the previous month. [The shopping example (Japanese)](first-question.md#前の説明を引き継げた実例) | I could go straight to comparing options without restating what I needed. I chose what to buy and placed the order. |
| December 10 | In the separate list of automatic suggestions, 46 of 50 had been replaced without being read. I moved the results to the chat I open first in the morning. [Failure report F-015 (Japanese)](failures/f-015-unread-patrol-proposals.md) | I can see the suggestions without opening a separate list. I still decide what to act on. I have not measured how often I take up a suggestion since the change. |
| December 16 | I passed an answer to another chat on its own, and it was taken as the answer to a different question. In the next handoff I passed the question and its answer together. [The material we updated afterward (Japanese)](skills.md) | The next editor can see which question the answer belongs to. If there is still more than one way to read it, the editor checks with me. |

The 46 of 50 counts unread suggestions before moving them. I have no before-and-after count for repeated explanations, follow-up clarifications, or missed journal entries.

<a id="examples"></a>

## Two routes I actually used

- **December 20, moving the README invitation.** I asked Ray in Orca on the Mac. Otter changed the working copy, then applied the edit to the public version. Ray checked that the invitation to ask one question was the first link on the public page and that it opened the Japanese prompt, then reported back. [The public change](https://github.com/yuki5v5yuki/llm-wiki-starter/commit/323a6d72c10b2a18d2d09ae3d00f644fee40f898)
- **December 21, trying a different groove for a song.** I asked for drafts that would let me compare changes in rhythm. Ray on the Mac asked Nautilus for drafts with different rhythms. Nautilus ran ACE Music v1 Flash on the OMEN's GPU. The audio came back to the Mac, where Ray checked the files and matched the listening levels. My listening notes and Ray's picks went into the wiki log separately.
