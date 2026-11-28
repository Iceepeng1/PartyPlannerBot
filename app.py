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
import textwrap
import shutil 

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

#game variables

#set up the party infromation
party_plan = ""
guest_list = ""
invited_guests = ""
party_size = 2

#set up reviews

review_number = 0
reviewer_number = ""
reviewer_name = ""
reviewer_personality = ""
reviewers = {} 
reviewer_names = []

#set varibles for the questions the player will ask the host
player_question_1 = ""
player_question_2 = ""
player_question_3 = ""
player_question_4 = ""
player_question_5 = ""
question_count = 0
questions_answered = 0
max_questions = 5

#set variables for the party host
party_host_number = int
party_host_name = ""
party_host_bg = ""
party_host_personality = ""

player_ready = False
client_colour = "\033[96m"
reset_colour = "\033[92m"
bot_colour = "\033[93m"
# create a list for holding the conversation between the player and the character
conversation_history = []

#Load game resouces

#connect the world lore
with open("world_lore.txt",encoding="utf-8") as file:
    world_lore = file.read()
# help python understand the lore by splitting the text by heading. (number and anme)
world_lore_chunks = re.split(r"(?m)(?=^\d+\.\s+)", world_lore)  
#debug check the number of chuncks
#print(len(world_lore_chunks))  
#for chunk in world_lore_chunks:
 #   print(chunk[:80])


#connect LLM instructions
with open("llm_instructions.txt", encoding="utf-8") as file:
     llm_instructions = file.read()
#debug did world lore load 
#print(world_lore[:200])
#print(llm_instructions[:200])

#define the terminal width for text wrapping
terminal_width = shutil.get_terminal_size().columns


def display_client_message(message):
    wrapped_message = textwrap.fill(message, width=terminal_width)
    print(f"{client_colour}{wrapped_message}{reset_colour}")

def display_bot_message(message):
        
    wrapped_message = textwrap.fill(message, width=terminal_width)
    print(f"{bot_colour}{wrapped_message}{reset_colour}")


# Greet the player and introduce the game (now shown in UI)
def start_game():
     return "great! let's meet your client!"


#find out if the player is ready to begin the game

def start_game():
    # Select the party host
    party_host_number = random.randint(1, max_characters)
    party_host_number = str(party_host_number)

    with open("galactic_party_characters.csv", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["number"] == party_host_number:
                 party_host_name = row["first_name"] + " " + row["last_name"]
                 party_host_bg = row["biography"]
                 party_host_personality = row["personality"]
                 party_host_data = row
                 break
    #Tell the player who the party host is

     


print(f"Your first client is {party_host_name}!")
print("please wait while we connect you to your client...")
# debug print data print(f"{party_host_data['biography']}")

# set the LLM prompts
system_prompt = f"""You are {party_host_name}.
    your background is {party_host_bg}.
    you need to host a party and require help from the user to plan it.
    Do not ask questions, only answer the user's questions.
    You are paying the user to help you, so treat them professionally. 
    You can reference {world_lore} for suggesting locations or referencing historical events.
    You can reference {reader} for other guests.
    when you answer keep in mind your {party_host_personality} and your {party_host_bg}."""
#Add character data to conversation history
conversation_history.append({"role": "system", "content": system_prompt})

#Have the random character introduce themseves to the character
user_prompt = f"""please introduce yourself, explain why you want to throw a party and ask for the players help in planning it.
 Keep your answer to 2-3 sentences. Always speak in the first person."""
conversation_history.append({"role": "user", "content": user_prompt})   



    # Create the request data with a dictionary
    request_data = {
        "model": model_id,
        "messages": conversation_history,
        "max_tokens": 512
    }

    # Convert the dictionary to JSON
    request_json = json.dumps(request_data).encode("utf-8")

    # Prepare the LLM request
    llm_request = urllib.request.Request(
        url=chat_url,
        data=request_json,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    # Connect to the LLM
    try:
        with urllib.request.urlopen(llm_request) as response:
            response_data = json.loads(response.read().decode("utf-8"))
            character_introduction = response_data["choices"][0]["message"]["content"]
            print(character_introduction)
            conversation_history.append({"role": "assistant", "content": character_introduction})

    except urllib.error.HTTPError as error:
        print(error.read().decode("utf-8"))

    return (
        f"Great! Let's meet your client {party_host_name}!",
        gr.update(visible=False),
        gr.update(visible=True)
    )


#Loop that givesthe player the chance to ask their first question to the character
while questions_answered < max_questions:
    player_question = input("What is your question for your client? ")
    question_count += 1
    questions_answered += 1
    # set the LLM prompts
    system_prompt = f"""You are {party_host_name}.
        your background is {party_host_bg}.
        you need to host a party and require help from the user to plan it.
        Do not ask questions, only answer the user's questions.
        do not discribe the party you want, only discribe yourself.
        You are paying the user to help you, so treat them professionally. 
        reference the world lore and maybe a friend, but don't give away too much information.
        when you answer keep in mind your {party_host_personality} and your {party_host_bg}."""

    #Have the random character introduce themseves to the character
    user_prompt = f"""please answer the following question from the player: {player_question}
     Keep your answer to 2-3 sentences. Always speak in the first person."""

    # create the Request data with a dictionary
    request_data = {
            "max_tokens": 512,
            "model": model_id,
            "messages":[
                {"role": "system", "content": system_prompt},
                 {"role": "user", "content" : user_prompt},
            
    ]
    }
    # print(json.dumps(request_data, indent=4))
    #convert the dictionary to JSON (JavaScriptObjectNotation) 
    #basically this turns data into something that can interact with something lese.  
    #best for complex data that needs an easy read formmat to share between computer programs
    request_json = json.dumps(request_data).encode("utf-8")
    # debug print request_json
    #print(request_json)

    #request the json data so the llm can be prompted.
    llm_request = urllib.request.Request(
            url=chat_url,
            data=request_json,
            headers={"Content-Type": "application/json"},
            method="POST"
                                         )


    # connect to the llm
    try:
        with urllib.request.urlopen(llm_request) as response:
            #debug print response
            #print(response.read().decode("utf-8"))
            response_data = json.loads(response.read().decode("utf-8"))
            character_answer = response_data["choices"][0]["message"]["content"]
            display_client_message(character_answer)


    except urllib.error.HTTPError as error:
        print(error.read().decode("utf-8"))

#plan the party
request_party_plan ="Now that you have spoken with your client please give a breif, though detailed discription of the party that meets their requirements"
display_bot_message(request_party_plan)
party_plan = input()

request_party_size = "How many guests should be invited to the party?"
display_bot_message(request_party_size)
party_size = int(input())

review_count = random.randint(2, 5)


request_guest_list = " Alright, are there any specific guests that you think will add character to the party? If so please list them by name"
display_bot_message(request_guest_list)
invited_guests = input()

# Show confirmed party plan and guest list and ask if ready to submit the plan to the Galctic Parties implimentation team
party_submission_notice = f"Thank you for submitting a party for {party_host_name} for {party_size} guests. You will receive up to {review_count} reviews after the party if any are recieved"
print(f"Requested reviews: {review_count}")
display_bot_message(party_submission_notice)

#choose party attendees
for review_number in range(1, review_count +1):
    reviewer_number = random.randint(1, max_characters)
    with open("galactic_party_characters.csv", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["number"] == str(reviewer_number):
                 reviewer_personality = row["personality"]
                 reviewer_name = row["first_name"]+ " " + row["last_name"]

                 reviewers[review_number] = {
                      "character_id": row["character_id"],
                      "name" : reviewer_name,
                      "personality": reviewer_personality,
                      "character_data": row
                 }

                 reviewer_names.append(reviewer_name)
                 
                 break
                    
print(reviewer_names)
print(f"Selected reviewers: {len(reviewers)}") 
#create the reviews
party_reviews = []
for review_number in reviewers:
     reviewer_name = reviewers[review_number]["name"]
     reviewer_personality = reviewers[review_number]["personality"]
     reviewer_data = reviewers[review_number]["character_data"]
     print(f"Generating review number {review_number}")
     system_prompt = f""" you are {reviewer_name}.
     Your personality is {reviewer_personality}.
     Your character information is {reviewer_data}.
     You have just attended a party hosted by {party_host_name}.
     The party takes place in the world discribed in {world_lore}.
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

#look through the CVS, choose characters, print reviews

     request_data = {
        "max_tokens": 512,
        "model": model_id,
        "messages":[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt} 
            
        ]
        }

     request_json = json.dumps(request_data).encode("utf-8")

 #request the json data so the llm can be prompted.
     llm_request = urllib.request.Request(
         url=chat_url,
         data=request_json,
         headers={"Content-Type": "application/json"},
         method="POST"
         )


    # connect to the llm
     try:
         with urllib.request.urlopen(llm_request) as response:
             response_data = json.loads(response.read().decode("utf-8"))
             character_review = response_data["choices"][0]["message"]["content"]

             party_reviews.append({
                 "name": reviewer_name,
                 "review": character_review
             })

             display_client_message(f"{reviewer_name}: {character_review}")

     except urllib.error.HTTPError as error:
         print(error.read().decode("utf-8"))
#submit the party plan and guest list to the LLM

#debug print
print(len(party_reviews))

#build the Gradio UI
with gr.Blocks() as demo:
     gr.Markdown("# Galactic Party Planner")
#welcome Screen
     with gr.Column() as welcome_panel:
          gr.Markdown(welcome_message)
          start_button = gr.Button("Plan a Party")
# Interview screen
     with gr.Column(visible=False) as interview_panel:
          gr.Markdown("## client Interview")       
          game_message = gr.Textbox(
              label="Galactic Party Planner HQ",
              interactive=False)
# connect buttons to functions
     start_button.click(
            fn=start_game,
            inputs=None,
            outputs=[game_message, welcome_panel, interview_panel]
            )


demo.launch()

