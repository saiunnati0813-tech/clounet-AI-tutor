from groq import Groq

client = Groq(api_key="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")

response = client.chat.completions.create(
    model="llama3-8b-8192",
    messages=[{"role": "user", "content": "Hello"}]
)

print(response.choices[0].message.content)