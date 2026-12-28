import React, { createContext, useContext } from "react";
import { DEFAULT_ACCENT, DEFAULT_ACCENT2, GRADES } from "./theme";

export type Look = { accent: string; accent2: string; grade: string; vertical: boolean };

export const LookContext = createContext<Look>({
  accent: DEFAULT_ACCENT,
  accent2: DEFAULT_ACCENT2,
  grade: GRADES.vivid,
  vertical: false,
});

export const useLook = () => useContext(LookContext);
export const useGrade = () => useContext(LookContext).grade;
export { React };
