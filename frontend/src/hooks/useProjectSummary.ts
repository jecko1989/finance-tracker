import { useCallback, useEffect, useRef, useState } from "react";
import * as api from "../services/api";
import type { ProjectSummary } from "../types";

export function useProjectSummary(projectId: number, fromDate?: string, toDate?: string) {
  const [summary, setSummary] = useState<ProjectSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const latest = useRef(0);

  const refresh = useCallback(() => {
    const n = ++latest.current;
    setLoading(true);
    return api
      .getProjectSummary(projectId, { fromDate, toDate })
      .then((s) => {
        if (n === latest.current) setSummary(s); // scarta risposte superate da una richiesta più recente
      })
      .finally(() => {
        if (n === latest.current) setLoading(false);
      });
  }, [projectId, fromDate, toDate]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return { summary, loading, refresh };
}
