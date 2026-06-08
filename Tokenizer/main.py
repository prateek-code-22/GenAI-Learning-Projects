import tiktoken

enc = tiktoken.encoding_for_model("gpt-4o")

# Tokens [25216, 1354, 0, 3673, 1308, 382, 2284, 379, 886]
text = "Hey there! My name is Prateek"
tokens = enc.encode(text)
print(text)
print("Tokens: ", tokens)

decode = enc.decode([25216, 1354, 0, 3673, 1308, 382, 2284, 379, 886])
print("Decoded: ", decode)

