import { useEffect, useState } from "react";

/** Loads data with an abortable request; re-runs when deps change. */
export function useFetch(loader, deps) {
  const [state, setState] = useState({ data: null, loading: true, error: "" });
  useEffect(() => {
    const ctrl = new AbortController();
    setState((s) => ({ ...s, loading: true, error: "" }));
    loader(ctrl.signal)
      .then((data) => setState({ data, loading: false, error: "" }))
      .catch((e) => {
        if (e.name !== "AbortError") setState({ data: null, loading: false, error: e.message || "Could not load" });
      });
    return () => ctrl.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  return state;
}
