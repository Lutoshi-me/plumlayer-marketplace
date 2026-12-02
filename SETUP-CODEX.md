# Set up Plumlayer in Codex

Do these steps once on each computer. You need a Plumlayer account and a ChatGPT plan. A full scope
list uses a large share of a plan's usage, so on a personal plan choose Plus or Pro.

## 1. Install Codex

Download Codex from https://developers.openai.com/codex/app, install it, and sign in with your
ChatGPT account.

## 2. Install Git (Windows only)

Download Git from https://git-scm.com/downloads/win and install it with the choices the installer
offers. Codex uses it to fetch the plugin. Then close Codex and open it again.

On a Mac, skip this step. If the Mac asks to install developer tools in step 3, press Install.

## 3. Add the plugin and sign in

1. In Codex, open Plugins and press Add a marketplace.
2. In Source, type `Lutoshi-me/plumlayer-marketplace` and press Add marketplace.
3. Find Plumlayer in the list and install it.
4. When Codex asks you to connect Plumlayer, sign in with your Plumlayer account in the browser
   window that opens.

If Codex doesn't ask, or later says Plumlayer needs you to sign in again, open Settings, then
Connections, and press Authenticate next to plumlayer.

## 4. Change two Codex settings

1. Open Settings, then Personalization, and press Edit AGENTS.md. Paste this paragraph at the end
   and save:

   ```text
   Plumlayer's skills start helpers, and some of those helpers start helpers of their own. When a Plumlayer helper's task or its rules file says to start a helper, that is an explicit request for sub-agents: start it as the task says, with the model and reasoning effort the task names.
   ```

2. Open your profile menu and press Open config.toml. Paste these lines at the end and save:

   ```toml
   [agents]
   max_concurrent_threads_per_session = 12

   [sandbox_workspace_write]
   writable_roots = ["~/.plumlayer"]
   ```

   If the file already has a line that reads `[agents]` or `[sandbox_workspace_write]`, put the
   line that goes under it right under the one already there instead.
3. Close Codex and open it again.

These let a scope run read six sheets at a time and keep its working files in the Plumlayer folder
in your home folder.

## 5. Run a project

1. Put the project's drawings and project manual in a folder of their own.
2. In Codex, start a new chat in that folder.
3. Below the message box, choose GPT-6.2-Sol at High, and choose Approve for me. With Ask for
   approval, Codex stops at each of the run's hundreds of steps until you approve it.
4. Type `$`, choose `plumlayer:project-setup`, and press Enter.
5. When project setup finishes, type `$`, choose `plumlayer:scope-run`, and press Enter.

Keep Codex open and the computer awake until the run finishes. If Codex stops at your plan's usage
limit, tell it to go on once the limit resets.

Plumlayer chooses a model for each of its helpers. Where your plan doesn't offer that model, the
helper runs on the model you chose above. The first run on a computer downloads Plumlayer's own copy
of Python into the Plumlayer folder; nothing else is installed.
