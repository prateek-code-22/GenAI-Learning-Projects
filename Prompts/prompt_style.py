# Prompt Style
# messages=[
#         {"role": "system", "content": SYSTEM_PROMPT},
#         {"role": "user", "content": "Hey can u tell me a joke "}
#     ]

# to write the above message instruction in different styles

#Alpaca-style - way of writing the prompy for particular model (optional)
### Instructions: <SYSTEM_PROMPT>\n
### InputL <USER_QUERY> 
### Response: 


# ChatML style - most model openAI and other uses.
{
    "role": "system" | "user" | "assistant"
    "content": "string"
}

#INST style
<|begin_of_text|>
<|system|>
<|user|>
<|assistant|>






