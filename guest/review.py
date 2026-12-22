"""An offline RLD job. Its only input is the count a caller provides."""
from rld import Job


def main(job: Job):
    preview = job.argv[1:] == ["--preview-push"]
    if not job.argv or (len(job.argv) > 1 and not preview):
        raise ValueError("Supply COUNT [--preview-push]")
    if preview and not job.dry_run:
        raise ValueError("Phone previews require --dry-run")
    count = int(job.argv[0])
    batch = job.config["batch_size"]
    if count < 0 or type(batch) is not int or batch < 1:
        raise ValueError("The count must be nonnegative and batch_size a positive integer")

    ready = count >= batch
    crossed = ready and not job.state.get("ready", False)
    job.state["ready"] = ready
    job.log("review", waiting=count, threshold=batch, crossed=int(crossed))
    if crossed and preview:
        job.notify("Review queue", "A batch is ready for review.")
    return {"count": count, "new_batch": crossed}
