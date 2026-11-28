# PartyPlannerBot
This is a sci-fi party planning game I made to practice python and connecting local llms and interaction with gradio
The ideas for the setting were made by me. The lore content and character spreadsheet were created by ChatGPT after I had it interview me for the details about the game universe and possible characters. For coding, I prompted ChatGPT to act as a tutor and debugger to help me program the orginal main.py file. However, When trying to convert to gradio for better user interaction I made an error with indentions and ended up generating the usable gradio version app_repaired.py file due to time constraints.  The game is still fun and I hope to add more features such as a memory for previous parties so characters can reference them.  If I have time I may also get rid of the AI generated character and world content and update it with my own.

Quick Start (Recommended)

Clone or download this repository.

Install uv: https://docs.astral.sh/uv/getting-started/installation/

Open LM Studio and load Ministral 3 14B Reasoning.

Start the LM Studio local inference server on port 1234.

Open a terminal in the project directory and run:

uv run app_repaired.py

Open the local URL displayed in the terminal.

uv automatically manages the Python environment and required dependencies.

Note: The first launch may take longer because dependencies need to be installed. All NPC dialogue and party reviews are generated locally, so response times depend on available hardware.

# Galactic Party Planner

## About the Game

Galactic Party Planner is an AI-powered party planning game set in a fictional science-fiction universe.

The player takes on the role of a professional party planner at Galactic Party Planning Incorporated. Following the company's Pentatonic Promise, the player must interview a randomly selected client using only five questions before designing their ideal party.

## 1. Software Requirements

Before running the game, please install:

- Python — https://www.python.org/downloads/
- LM Studio — https://lmstudio.ai/

The game runs locally and does not require an OpenAI account, API key or paid AI subscription.

An internet connection is required for the initial software, dependency and model downloads.

## 2. Setting Up the Local Language Model

1. Open LM Studio.
2. Search for and download **Ministral 3 14B Reasoning**.
3. Load the model.
4. Navigate to the Developer section of LM Studio.
5. Start the local inference server on port **1234**.

The game is configured to use the following model identifier:

`mistralai/ministral-3-14b-reasoning`

The application communicates with LM Studio through the following local endpoint:

`http://localhost:1234/v1/chat/completions`

LM Studio must remain running while playing the game.

If using a different model, update the `model_id` variable in `app_repaired.py` to match the model identifier in LM Studio. Alternative models have not been fully tested.

## 3. Installing the Game

Download or clone this GitHub repository.

If downloading as a ZIP file, extract the contents before continuing.

Open a terminal in the extracted project folder.

### Windows (PowerShell)

Create a virtual environment:

```powershell
python -m venv .venv
```

Install the required Python dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### macOS / Linux

Create a virtual environment:

```bash
python3 -m venv .venv
```

Install the required dependencies:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

## 4. Launching the Game

Make sure the model is loaded and the LM Studio server is running.

### Windows (PowerShell)

```powershell
.\.venv\Scripts\python.exe app_repaired.py
```

### macOS / Linux

```bash
.venv/bin/python app_repaired.py
```

The terminal should display a local URL, normally:

http://127.0.0.1:7860

Open this address in a web browser to play the game.

Keep both the Python terminal and LM Studio running during gameplay.

## 5. How to Play

1. Click **Plan a Party**.
2. Wait for your randomly selected client to introduce themselves.
3. Ask your client five questions.
4. Use your private notebook to record important information.
5. Design a party based on what you have learned.
6. Submit your party plan.
7. Receive personalized reviews from party attendees, including ratings out of five party hats.

**Please note:** All character dialogue and reviews are generated in real time by the local language model. Depending on the available hardware, responses may take several seconds or longer. Generating multiple party reviews can take several minutes.

## 6. Project Files

| File | Purpose |
|---|---|
| `app_repaired.py` | Main playable Gradio application |
| `main.py` | Original terminal-based prototype |
| `galactic_party_characters.csv` | Database of 30 fictional characters |
| `world_lore.txt` | Fictional setting and world information |
| `llm_instructions.txt` | Language model instructions |
| `requirements.txt` | Python dependencies |

Keep the game files together in the same directory.

## 7. Technical Features

- Local LLM inference through LM Studio.
- Gradio browser-based user interface.
- Dynamic NPC dialogue.
- Structured character data retrieval from CSV.
- World lore integration.
- Character-specific system prompts.
- Conversation history and session state.
- Procedurally generated party reviews.

## 8. Troubleshooting

**The Plan a Party button appears unresponsive**

Check LM Studio to see whether the model is processing the request. The interface waits for the generated response.

**Connection error**

Make sure the LM Studio local server is running on port 1234 and that the language model is loaded.

**ModuleNotFoundError: No module named 'gradio'**

Repeat the dependency installation step using the virtual environment's Python interpreter.

**Model not found**

Check that the model identifier in LM Studio matches the `model_id` variable in `app_repaired.py`.

## 9. Known Limitations

This game is a functional academic prototype.

- Response times depend on hardware and model performance.
- Party reviews are generated sequentially.
- Specific guest invitations do not yet influence attendee selection.
- Character relationships and memories do not persist between games.
- Generated dialogue may occasionally deviate from character instructions.

## 10. AI Usage and Development

The original game concept, gameplay mechanics and creative direction were developed by me.

ChatGPT was used as a collaborative worldbuilding partner, character generation tool and programming tutor.

The original terminal-based prototype was developed incrementally as part of a learning process involving Python, local language model inference, structured data retrieval and prompt engineering.

ChatGPT also assisted with debugging and implementing the final Gradio conversion.

All NPC dialogue and party reviews during gameplay are generated locally through LM Studio.

