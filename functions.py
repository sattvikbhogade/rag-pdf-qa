import inngest
from data_loader import ingest_pdf

inngest_client = inngest.Inngest(app_id="rag_app", is_production=False)

@inngest_client.create_function(
    fn_id="ingest-pdf",
    trigger=inngest.TriggerEvent(event="app/ingest.pdf"),
)
async def ingest_pdf_fn(ctx: inngest.Context) -> dict:
    data = ctx.event.data

    def do_ingest():
        return ingest_pdf(data["pdf_path"], data["source_id"], data["collection"])

    count = await ctx.step.run("ingest-pdf-step", do_ingest)
    return {"chunks_ingested": count}