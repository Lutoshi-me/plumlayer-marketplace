# Set up Plumlayer in Codex

Follow these steps to run Plumlayer from Codex, OpenAI's app for working with agents, on your own
ChatGPT plan. Do them once on each computer. They take about twenty minutes.

You need:

- A ChatGPT plan. Codex comes with ChatGPT plans, and the lower plans have tighter usage limits. A
  scope list for a full drawing set uses a large share of a plan's usage, so Plus or Pro is the
  practical choice.
- A Plumlayer account.
- On Windows, Git for Windows (step 3 installs it).

## 1. Install Codex

1. Download the Codex app for Windows or Mac from https://developers.openai.com/codex/app and
   install it.
2. Open Codex and sign in with your ChatGPT account.

## 2. Turn off model training

On a personal ChatGPT plan (Free, Plus or Pro), OpenAI may use what you do in Codex to train its
models. That includes the drawings, the project manual and the project details that pass through
Codex while it works on your projects.

1. In Codex, open Settings, then Data controls.
2. Turn off "Improve the model for everyone".

The same setting covers ChatGPT and Codex, so you can also turn it off in ChatGPT under Settings,
then Data controls. Even with the setting off, OpenAI may use a whole conversation when you rate one
of its answers with a thumbs up or down, so leave the ratings alone in Plumlayer work.

Business, Enterprise and Edu plans don't use your work for training unless your company turns it
on.

## 3. On Windows, install Git and make its shell reachable

Codex uses Git to fetch the Plumlayer plugin, and Plumlayer's own steps on your computer run through
the shell that comes with Git. On a Mac, skip this step; if the Mac asks to install its command line
developer tools when you add the plugin in step 4, press Install.

1. Download Git for Windows from https://git-scm.com/downloads/win and install it with the choices
   the installer offers.
2. Open PowerShell from the Start menu, paste this line, and press Enter:

   ```powershell
   [Environment]::SetEnvironmentVariable('Path', [Environment]::GetEnvironmentVariable('Path', 'User') + ';C:\Program Files\Git\bin', 'User')
   ```

   If you installed Git in another folder, put that folder's `bin` folder in place of
   `C:\Program Files\Git\bin`.
3. Close Codex completely and open it again, so it picks up the change.

## 4. Add the Plumlayer plugin

1. In Codex, open Plugins.
2. Press Add a marketplace. In Source, type `Lutoshi-me/plumlayer-marketplace`, leave the other
   boxes empty, and press Add marketplace.
3. Find Plumlayer in the list and install it.

If you use Codex from a terminal instead, run these two commands:

```sh
codex plugin marketplace add Lutoshi-me/plumlayer-marketplace
codex plugin add plumlayer@plumlayer
```

## 5. Sign in to Plumlayer

Codex asks you to connect Plumlayer when you install it, or the first time a step uses it. When it
asks, your browser opens: sign in with your Plumlayer account and allow access. Codex then reads and
records only on your own company's projects.

If Codex doesn't ask, open Settings, then Connections, find plumlayer, and press Authenticate. From
a terminal, run `codex mcp login plumlayer`.

Your sign-in runs out after a while. When Codex says Plumlayer needs you to sign in again, do this
step again, then tell Codex to go on.

## 6. Let Plumlayer's helpers start helpers of their own

A scope list run splits the work into helpers: Codex starts a helper for each group of sheets, and
that helper starts one more for each sheet. Codex lets a helper start another only when your
instructions for Codex say so.

1. In Codex, open Settings, then Personalization. Under Custom instructions, press Edit AGENTS.md.
2. Add this paragraph at the end of the file, and save it:

   ```text
   Plumlayer's skills start helpers, and some of those helpers start helpers of their own. When a Plumlayer helper's task or its rules file says to start a helper, that is an explicit request for sub-agents: start it as the task says, with the model and reasoning effort the task names.
   ```

## 7. Let more helpers run at once

Codex runs three helpers at once unless you raise it, so a scope list run reads one sheet at a time.
Raise it to twelve, and the run reads six sheets at a time.

1. In Codex, open your profile menu and press Open config.toml. In the steps below, a line counts
   even with spaces before it or a note starting with `#` after it.
2. If the file has a line that starts `max_threads`, delete that line.
3. If the file has a line that starts `max_concurrent_threads_per_session`, change the number on it
   to 12. Otherwise, if the file has a line that reads `[agents]`, add this line right under it:

   ```toml
   max_concurrent_threads_per_session = 12
   ```

   Otherwise, add these two lines at the end of the file:

   ```toml
   [agents]
   max_concurrent_threads_per_session = 12
   ```
4. Save the file, then close Codex completely and open it again.

More helpers at once finish the run sooner, and use your plan's usage sooner too.

## 8. Choose the model and permissions for a run

Below the message box in Codex:

1. Choose GPT-6.2-Sol, at High.
2. Choose Approve for me in the permissions menu. A scope list run takes hundreds of steps on your
   computer: it writes its working files in the Plumlayer folder in your home folder, runs
   Plumlayer's helper programs, and calls Plumlayer. With Ask for approval, Codex stops at each one
   until you approve it. With Approve for me, Codex approves the ordinary ones itself, which OpenAI
   says can use more of your plan.

## 9. Start a project

1. Put the project's drawings and project manual in a folder of their own.
2. In Codex, start a new chat in that folder. Type `$`, choose `plumlayer:project-setup` from the
   list, and press Enter.
3. When project setup finishes, type `$`, choose `plumlayer:scope-run`, and press Enter to build
   the scope list. In Codex, project setup does not go on into the scope list by itself.

Keep Codex open and the computer awake until the run finishes. At your plan's usage limit Codex
stops; once the limit resets, tell Codex to go on and the run picks up where it stopped.

## Which model each helper runs on

Plumlayer chooses the model for each helper Codex starts:

- GPT-6.2-Sol, at medium: the helpers that read each sheet and each part of the project manual,
  review each bid package and add its standard lines, orient on a new set and draft its bid
  packages, name the sheets of an upload, size a new delivery, recheck the scope list against a
  new delivery, run each pass of the scope list run, and copy large answers from Plumlayer to your
  computer.
- GPT-6.2-Astra, at high: the helper that reads open Questions against a new delivery, and the
  helper that folds the bid packages into what one kind of firm bids.

The chat you talk to runs on the model you choose in step 8. Where your plan or your version of
Codex does not offer one of these models, that helper runs on the chat's model instead.

## What Plumlayer does on your computer

Plumlayer's own steps change files only in the Plumlayer folder in your home folder. The first time
they run, they download Plumlayer's own copy of Python into that folder and use it from then on,
and nothing is installed for the rest of the computer. They send only to your Plumlayer account.

## Updating

Start a new chat after Plumlayer updates, so Codex picks up the new version. From a terminal, run
`codex plugin marketplace upgrade plumlayer` to fetch the newest version.
