"""Optional Gradio UI (scaffold)."""

from __future__ import annotations

from typing import Any


def build_app() -> Any:
    import gradio as gr  # type: ignore[import-not-found]

    def placeholder(document: str, question: str) -> str:
        return "Scaffold only — the analysis pipeline is not implemented."

    with gr.Blocks(title="BidaBida") as demo:
        gr.Markdown("# BidaBida\nGovernment bid-readiness and tender-compliance copilot.")
        with gr.Row():
            with gr.Column():
                document = gr.Textbox(label="Document text", lines=10)
                question = gr.Textbox(label="Question")
            with gr.Column():
                output = gr.Markdown()
        gr.Button("Analyze").click(placeholder, inputs=[document, question], outputs=output)
    return demo


def launch() -> None:
    build_app().launch(server_name="0.0.0.0", server_port=7860)
