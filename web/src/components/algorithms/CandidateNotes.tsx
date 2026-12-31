import { useState } from "react";

import { Button } from "@/components/ui/primitives";
import { api } from "@/lib/api";
import { notesStamp } from "@/lib/algorithms";
import { rememberedOperator } from "@/lib/control";
import type { Candidate } from "@/types/algorithms";

/**
 * The operator's own words about a candidate, editable at every stage
 * (server/algorithms.py write_notes). The page polls every ten seconds, so
 * the draft is kept here and `seen` is the note it began from: saving over
 * one written meanwhile in another tab is refused, not merged.
 */
export function CandidateNotes({
  candidate,
  onChanged,
}: {
  candidate: Candidate;
  onChanged: () => void;
}) {
  const notes = candidate.notes ?? null;
  const [draft, setDraft] = useState<{ text: string; seen: string | null } | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const save = async () => {
    if (!draft) return;
    setBusy(true);
    setError(null);
    try {
      await api.writeNotes(candidate.id, { ...draft, operator: rememberedOperator() });
      setDraft(null);
      onChanged();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : String(cause));
    } finally {
      setBusy(false);
    }
  };

  const edit = () => {
    setError(null);
    setDraft({ text: notes?.text ?? "", seen: notes?.updated_at ?? null });
  };

  if (draft) {
    return (
      <div className="space-y-2">
        <textarea
          autoFocus
          className="min-h-24 w-full rounded-md border border-input bg-background p-2 text-sm"
          aria-label={`Notes on ${candidate.label}`}
          placeholder="Why you kept it, what to watch for, what you decided…"
          maxLength={20000}
          value={draft.text}
          onChange={(event) => setDraft({ ...draft, text: event.currentTarget.value })}
        />
        <div className="flex gap-2">
          <Button disabled={busy || draft.text === (notes?.text ?? "")} onClick={() => void save()}>
            Save notes
          </Button>
          <Button variant="outline" disabled={busy} onClick={() => setDraft(null)}>
            Cancel
          </Button>
        </div>
        {error ? <p className="text-xs text-loss">{error}</p> : null}
      </div>
    );
  }

  if (!notes) {
    return (
      <button
        type="button"
        className="text-xs text-muted-foreground underline-offset-2 hover:underline"
        onClick={edit}
      >
        Add notes
      </button>
    );
  }

  return (
    <div className="space-y-1 rounded border border-border bg-secondary/20 p-2">
      <p className="max-h-60 overflow-auto whitespace-pre-wrap break-words">{notes.text}</p>
      <p className="text-xs text-muted-foreground">
        {notesStamp(notes)}{" "}
        <button type="button" className="underline-offset-2 hover:underline" onClick={edit}>
          Edit notes
        </button>
      </p>
    </div>
  );
}
