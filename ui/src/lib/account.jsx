import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { createChild as apiCreateChild, getMe, getToken, login as apiLogin, register as apiRegister, setToken } from "./api.js";
import { load, save } from "./storage.js";

const AccountContext = createContext(null);

/** Signed-in parent or teacher, their children or classes, and the child currently using the app. */
export function AccountProvider({ children }) {
  const [user, setUser] = useState(null);
  const [kids, setKids] = useState([]);
  const [classes, setClasses] = useState([]);
  const [activeChildId, setActiveChildId] = useState(() => load("didi.child", ""));
  const [ready, setReady] = useState(!getToken());

  const refresh = useCallback(async () => {
    if (!getToken()) { setUser(null); setKids([]); setClasses([]); setReady(true); return; }
    try {
      const me = await getMe();
      setUser(me.user);
      setKids(me.children || []);
      setClasses(me.classes || []);
    } catch {
      setToken("");
      setUser(null);
    } finally {
      setReady(true);
    }
  }, []);

  useEffect(() => { refresh(); }, [refresh]);
  useEffect(() => {
    const out = () => { setUser(null); setKids([]); setClasses([]); };
    window.addEventListener("didi:signed-out", out);
    return () => window.removeEventListener("didi:signed-out", out);
  }, []);
  useEffect(() => save("didi.child", activeChildId), [activeChildId]);

  // keep a valid active child selected
  useEffect(() => {
    if (kids.length && !kids.some((k) => k.id === activeChildId)) setActiveChildId(kids[0].id);
    if (!kids.length && activeChildId && user) setActiveChildId("");
  }, [kids, activeChildId, user]);

  const signIn = useCallback(async (email, password) => {
    const res = await apiLogin({ email, password });
    setToken(res.token);
    await refresh();
    return res.user;
  }, [refresh]);

  const signUp = useCallback(async (body) => {
    const res = await apiRegister(body);
    setToken(res.token);
    await refresh();
    return res.user;
  }, [refresh]);

  const signOut = useCallback(() => {
    setToken("");
    setUser(null);
    setKids([]);
    setClasses([]);
    setActiveChildId("");
  }, []);

  const addChild = useCallback(async (body) => {
    const child = await apiCreateChild(body);
    await refresh();
    setActiveChildId(child.id);
    return child;
  }, [refresh]);

  const value = useMemo(() => ({
    ready, user, kids, classes, refresh, signIn, signUp, signOut, addChild,
    activeChild: kids.find((k) => k.id === activeChildId) || null,
    setActiveChildId,
    isTeacher: user?.role === "teacher" || user?.role === "admin",
  }), [ready, user, kids, classes, refresh, signIn, signUp, signOut, addChild, activeChildId]);

  return <AccountContext.Provider value={value}>{children}</AccountContext.Provider>;
}

export const useAccount = () => useContext(AccountContext);
