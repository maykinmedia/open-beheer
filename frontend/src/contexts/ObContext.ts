import { createContext } from "react";
import { User } from "~/types";

type OBContext = {
  user: User | null;
};

export const OBContext = createContext<OBContext>({
  user: null,
});
