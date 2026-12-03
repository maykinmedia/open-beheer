import { createContext } from "react";
import { components } from "~/types";

type ZgwContext = {
  catalogiChoices: components["schemas"]["list_OBOption_str_"];
};

export const ZgwContext = createContext<ZgwContext>({
  catalogiChoices: [],
});
