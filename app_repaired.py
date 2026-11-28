''' this is a party planning game in which the player
    You will be introduced to a character that needs to throw a party
    you have 5 questions to get to know the character and then you must
    plan the perfect party for them. 

    This version is the app version that uses Gradio to create a user interface.
    AI notes:  I used ChatGPT to generate the world lore and characters after 
    conducting an interview with me to understand the setting and insperation.
    I also used ChatGPT as a tutor to walk me through a review of python and setting everything up in the code.
    So although much of the game is AI generated the idea was mine and 
    I worked through every step rather than just asking for the whole game to be generated.
'''


#import libraries:

import random
import csv
import urllib.request
import urllib.error
import json

# allows python to recognize patterns in text (this is how it can undersatnd the world lore)
import re

# import gradio
import gradio as gr 

# Configurations and constraints

#size of the character database and number of questions the player can ask
max_characters = 30
max_questions = 5

#local LLM addresses 
url = "http://localhost:1234/v1/models"
model_url ="http://localhost:1234/v1/models"
chat_url = "http://localhost:1234/v1/chat/completions"
model_id = "mistralai/ministral-3-14b-reasoning"   

#set welcome message
welcome_message = "Welcome to the team Galactic Party Planner! Here at Galactic Party Planning Incorperated We specialize in party design. We believe that every party should be as unique as the person throwing it! Today you will be introduced to your first client. Thanks to our amazing Pentatonic Promise,you must plan the perfect party with the answers to only five questions. So, ask your client 5 questions, then suggest: a party location, type, food, drinks, and the guest list. Good Luck!"

#setting up the data needed for connection with the local LLM
# Load world lore
with open("world_lore.txt", encoding="utf-8") as file:
    world_lore = file.read()

world_lore_chunks = re.split(r"(?m)(?=^\d+\.\s+)", world_lore)

# Load LLM instructions
with open("llm_instructions.txt", encoding="utf-8") as file:
    llm_instructions = file.read()


# Gradio conversion: session state replaces terminal globals.

def request_llm(messages):
    request_data = {"model": model_id, "messages": messages, "max_tokens": 2048}
    request_json = json.dumps(request_data).encode("utf-8")
    llm_request = urllib.request.Request(
        url=chat_url, data=request_json,
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(llm_request, timeout=180) as response:
            response_data = json.loads(response.read().decode("utf-8"))
            answer = response_data["choices"][0]["message"]["content"]
            if not answer or not answer.strip():
                raise ValueError("The model returned no answer. Check its token limit.")
            return answer
    except urllib.error.HTTPError as error:
        raise gr.Error(error.read().decode("utf-8")) from error
    except (OSError, ValueError, KeyError, IndexError) as error:
        raise gr.Error(f"LM Studio request failed: {error}") from error


def load_characters():
    with open("galactic_party_characters.csv", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def start_game():
    party_host_data = random.choice(load_characters())
    party_host_name = party_host_data["first_name"] + " " + party_host_data["last_name"]
    party_host_bg = party_host_data["biography"]
    party_host_personality = party_host_data["personality"]
    system_prompt = f"""You are {party_host_name}.
    Your background is {party_host_bg}.
    You need to host a party and require help from the user to plan it.
    Do not ask questions after your introduction, only answer the user's questions.
    Do not describe the party you want, only describe yourself and your planet.
    You are paying the user to help you, so treat them professionally.
    You can reference {world_lore} for locations or historical events.
    Your personality is {party_host_personality}.
    Your character information is {party_host_data}.
    World instructions: {llm_instructions}
    Keep answers to 2-3 sentences and speak in the first person and do not include information about the party or questions in your responses or introduction."""
    user_prompt = "Please introduce yourself, explain why you want to throw a party. Do not discribe the party you want to throw. do not ask questions. and ask for the player's help in planning the party. keep your answer short only 2-3 sentences "
    conversation_history = [{"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}]
    character_introduction = request_llm(conversation_history)
    conversation_history.append({"role": "assistant", "content": character_introduction})
    chat = [{"role": "assistant", "content": character_introduction}]
    state = {"party_host_name": party_host_name, "party_host_data": party_host_data,
             "conversation_history": conversation_history, "questions_answered": 0, "chat": chat}
    return (f"Your first client is {party_host_name}!", gr.update(visible=False),
            gr.update(visible=True), chat, state)


def ask_question(player_question, state):
    if not state or state["questions_answered"] >= max_questions:
        raise gr.Error("The interview is not active.")
    player_question = player_question.strip()
    if not player_question or player_question.count("?") > 1:
        raise gr.Error("Please ask one question at a time.")
    history = state["conversation_history"] + [{"role": "user", "content": player_question}]
    character_answer = request_llm(history)
    history.append({"role": "assistant", "content": character_answer})
    chat = state["chat"] + [{"role": "user", "content": player_question},
                            {"role": "assistant", "content": character_answer}]
    count = state["questions_answered"] + 1
    state = dict(state, conversation_history=history, chat=chat, questions_answered=count)
    finished = count >= max_questions
    return chat, state, "", f"Questions answered: {count}/{max_questions}", gr.update(visible=not finished), gr.update(visible=finished)


def submit_party(party_plan, party_size, invited_guests, state):
    if not state or state["questions_answered"] < max_questions:
        raise gr.Error("Finish the interview first.")
    if not party_plan.strip() or party_size is None or party_size < 1 or int(party_size) != party_size:
        raise gr.Error("Enter a party description and a positive whole number of guests.")
    party_size = int(party_size)
    party_host_name = state["party_host_name"]
    review_count = random.randint(min(2, party_size), min(5, party_size))
    # Prototype: random reviewers; specific invitations are not yet resolved.
    reviewers = random.choices(load_characters(), k=review_count)
    reviewer_names = [row["first_name"] + " " + row["last_name"] for row in reviewers]
    party_reviews = []
    for reviewer_data, reviewer_name in zip(reviewers, reviewer_names):
        reviewer_personality = reviewer_data["personality"]
        system_prompt = f""" you are {reviewer_name}.
        Your personality is {reviewer_personality}.
        Your character information is {reviewer_data}.
        You have just attended a party hosted by {party_host_name}.
        The party takes place in a world discribed in {world_lore}.
        The party had {party_size} attendees.
        The discription of the party is {party_plan}
        The following guests attended the party: {reviewer_names}.
    
        """    
        user_prompt = f"""Using the information above create a review from 
        the point of view of {reviewer_name}.
        Utilizing the information about this character create a short 
        review of the party ending with a rating out of 5 party hats, with 5 
        being the best party the character has attended and 0 being the character 
        would never attend such a party again.
        Speak in the first person and keep your review to 3-5 sentences.""" 

        character_review = request_llm([{"role": "system", "content": system_prompt},
                                        {"role": "user", "content": user_prompt}])
        party_reviews.append({"name": reviewer_name, "review": character_review})
    return f"Party for {party_host_name} — {party_size} guests\n\n" + "\n\n".join(
        f"### {review['name']}\n{review['review']}" for review in party_reviews)


# Build the Gradio UI
with gr.Blocks() as demo:
    gr.Markdown("# Galactic Party Planner")
    game_state = gr.State(None)
    with gr.Column() as welcome_panel:
        gr.Markdown(welcome_message)
        start_button = gr.Button("Plan a Party")
    with gr.Column(visible=False) as interview_panel:
        game_message = gr.Textbox(label="Galactic Party Planner HQ", interactive=False)
        with gr.Row():
            with gr.Column(scale=2):
                with gr.Column() as questions_panel:
                    gr.Markdown("## Client Interview")
                    # Gradio 6 uses message dictionaries by default; Gradio 5 needs type.
                    chat_options = {"type": "messages"} if int(gr.__version__.split(".")[0]) < 6 else {}
                    chat = gr.Chatbot(**chat_options)
                    counter = gr.Markdown("Questions answered: 0/5")
                    question = gr.Textbox(label="Your question")
                    ask_button = gr.Button("Ask question")
                with gr.Column(visible=False) as planning_panel:
                    gr.Markdown("## Plan the party")
                    plan = gr.Textbox(label="Party description", lines=5)
                    size = gr.Number(label="Number of guests", value=2, precision=0)
                    guests = gr.Textbox(label="Specific invitations")
                    submit_button = gr.Button("Submit party")
                    reviews = gr.Markdown()
            with gr.Column(scale=1):
                notes = gr.Textbox(label="Your private notes", lines=16,
                    value="Location:\n\nVibe:\n\nFood & drinks:\n\nGuests:\n\nActivities:\n",
                    interactive=True
                    )
    start_button.click(start_game, inputs=None,
        outputs=[game_message, welcome_panel, interview_panel, chat, game_state])
    ask_button.click(ask_question, inputs=[question, game_state],
        outputs=[chat, game_state, question, counter, questions_panel, planning_panel])
    submit_button.click(submit_party, inputs=[plan, size, guests, game_state], outputs=reviews)

if __name__ == "__main__":
    demo.launch()
