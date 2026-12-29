"use client";

import { useEffect, useRef, useState } from "react";
import { type LanguageId, fetchDrafts, saveDraft } from "@/lib/api";

export type SaveStatus = "idle" | "saving" | "saved" | "error";

export function useDraftAutosave(
  slug: string,
  starterCode: Record<LanguageId, string>,
) {
  const [buffers, setBuffers] = useState<Record<LanguageId, string>>(() => ({
    java: starterCode.java ?? "",
    python: starterCode.python ?? "",
    cpp: starterCode.cpp ?? "",
  }));
  const [saveStatus, setSaveStatus] = useState<SaveStatus>("idle");
  const timersRef = useRef<Partial<Record<LanguageId, ReturnType<typeof setTimeout>>>>({});

  useEffect(() => {
    let active = true;
    fetchDrafts(slug)
      .then((drafts) => {
        if (!active) return;
        setBuffers({
          java: drafts.java ?? starterCode.java ?? "",
          python: drafts.python ?? starterCode.python ?? "",
          cpp: drafts.cpp ?? starterCode.cpp ?? "",
        });
      })
      .catch(() => {});
    return () => {
      active = false;
      for (const timer of Object.values(timersRef.current)) {
        if (timer) clearTimeout(timer);
      }
      timersRef.current = {};
    };
  }, [slug, starterCode]);

  async function persistDraft(targetLang: LanguageId, code: string) {
    setSaveStatus("saving");
    try {
      await saveDraft(slug, targetLang, code);
      setSaveStatus("saved");
    } catch {
      setSaveStatus("error");
    }
  }

  function updateCode(targetLang: LanguageId, nextCode: string) {
    setBuffers((prev) => ({ ...prev, [targetLang]: nextCode }));
    const existing = timersRef.current[targetLang];
    if (existing) clearTimeout(existing);
    timersRef.current[targetLang] = setTimeout(() => {
      delete timersRef.current[targetLang];
      void persistDraft(targetLang, nextCode);
    }, 800);
  }

  function resetLanguage(targetLang: LanguageId) {
    const starter = starterCode[targetLang] ?? "";
    const existing = timersRef.current[targetLang];
    if (existing) {
      clearTimeout(existing);
      delete timersRef.current[targetLang];
    }
    setBuffers((prev) => ({ ...prev, [targetLang]: starter }));
    void persistDraft(targetLang, starter);
  }

  return { buffers, saveStatus, updateCode, resetLanguage };
}

