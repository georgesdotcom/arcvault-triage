from graph import graph

text = graph.get_graph().draw_mermaid()

with open("graph_diagram.md", "w", encoding="utf-8") as f:
    f.write("```mermaid\n" + text + "\n```\n")

print(text)