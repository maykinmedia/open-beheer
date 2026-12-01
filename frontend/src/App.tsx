import {
  BaseTemplate,
  Button,
  Card,
  ConfigContext,
  Outline,
  P,
  Solid,
  ToolbarItem,
  useDialog,
} from "@maykin-ui/admin-ui";
import "@maykin-ui/admin-ui/style";
import {
  Fragment,
  MouseEventHandler,
  createContext,
  use,
  useCallback,
  useMemo,
} from "react";
import { Outlet, useLocation, useNavigate, useNavigation } from "react-router";
import { API_URL } from "~/api/request";
import { useSidebar } from "~/hooks/useSidebar.tsx";
import { whoAmI } from "~/modules/accounts/api/auth";
import { Profile } from "~/modules/accounts/components/profile";
import { useService } from "~/modules/services/hooks/useService";
import { useCatalogi } from "~/modules/zgw/hooks/useCatalogi.tsx";
import { components } from "~/types";

import { useCurrentMatch } from "./hooks/useCurrentMatch";
import "./main.css";

type OBContext = {
  catalogiChoices: components["schemas"]["list_OBOption_str_"];
};

export const OBContext = createContext<OBContext>({
  catalogiChoices: [],
});

/** The base origin for all API requests. */
export const STATIC_URL =
  import.meta.env.MYKN_STATIC_URL || API_URL + "/static";

// Promise for user.
const pUser = whoAmI();

/**
 * This component serves as the entry point for the React app and renders the main UI structure.
 */
function App() {
  const user = use(pUser);
  const location = useLocation();
  const navigate = useNavigate();
  const { state } = useNavigation();
  const currentMatch = useCurrentMatch();
  const { service } = useService(user);
  const { catalogiChoices } = useCatalogi(service);

  const sidebar = useSidebar();

  // Determine whether we should render the base UI.
  const currentMatchHandle = currentMatch.handle as
    Record<string, unknown> | undefined;
  const hideUi = currentMatchHandle?.hideUi;

  /**
   * The primary navigation items.
   */
  const primaryNavigationItems = useMemo<ToolbarItem[]>(() => {
    // Login page should not show primary navigation.
    if (hideUi) {
      return [];
    }

    return [
      <Logo key="logo" about abbreviated />,
      {
        componentType: "button",

        key: "Catalogi",
        children: <Outline.Squares2X2Icon />,
        title: "Catalogi",
        onClick: () => navigate("/"),
        align: "start",
        pad: true,
      },
      "spacer",
      <Fragment key="spinner">
        {state !== "idle" ? (
          <P title="Bezig met laden...">
            <Solid.ArrowPathIcon
              spin
              stroke="var(--button-color-text-primary)"
            />
          </P>
        ) : undefined}
      </Fragment>,
      <Profile key="Profile" user={user} />,
    ];
  }, [location, state, user]);

  return (
    <BaseTemplate
      primaryNavigationItems={primaryNavigationItems}
      slotSidebar={sidebar}
      grid={!hideUi}
    >
      <ConfigContext.Provider
        value={{
          logo: <Logo />,
          templatesContentOnly: true,
          templatesGrid: false,
        }}
      >
        <OBContext.Provider value={{ catalogiChoices }}>
          <Outlet />
        </OBContext.Provider>
      </ConfigContext.Provider>
    </BaseTemplate>
  );
}

type LogoProps = {
  /** Whether to show the about box on click. */
  about?: boolean;

  /** Whether to use the short "abbreviated" icon instead of the logo. */
  abbreviated?: boolean;
};

function Logo({ about, abbreviated }: LogoProps) {
  const dialog = useDialog();

  const handleCLick = useCallback<MouseEventHandler<HTMLButtonElement>>(
    () =>
      dialog(
        "Over",
        <Card>
          <img
            className="ob-logo"
            alt="Open Beheer logo"
            src={`${STATIC_URL}/ico/open-beheer-logo.svg`}
          />
        </Card>,
        undefined,
        { size: "m" },
      ),
    [],
  );

  const image = (
    <img
      className="ob-logo"
      alt="Open Beheer logo"
      src={`${STATIC_URL}/ico/open-beheer-${abbreviated ? "icon" : "logo"}.svg`}
    />
  );

  return about ? (
    <Button
      size={abbreviated ? "xs" : undefined}
      square={abbreviated}
      variant="transparent"
      onClick={handleCLick}
    >
      {image}
    </Button>
  ) : (
    image
  );
}

export default App;
