import ollama
response = ollama.chat(model='gemma3:4b', messages=[{'role': 'user', 'content': 'Say hello in 5 words.'}])
print(response['message']['content'])