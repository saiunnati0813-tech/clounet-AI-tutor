from backend.agents import build_graph

graph = build_graph()

print("\n--- CHAT TEST ---")
chat = graph.invoke({"input": "What is cloud computing?"})
print(chat["output"])

print("\n--- PDF TEST ---")
pdf = graph.invoke({"pdf_text": "TCP is a reliable transport protocol used in networking."})
print(pdf["output"])

print("\n--- IMAGE TEST ---")
image = graph.invoke({"image_desc": "OSI model diagram with 7 layers"})
print(image["output"])

print("\n--- VOICE TEST ---")
voice = graph.invoke({"voice_text": "Explain routing in networking"})
print(voice["output"])