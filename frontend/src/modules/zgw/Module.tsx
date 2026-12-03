import "@maykin-ui/admin-ui/style";
import { useContext } from "react";
import { Outlet } from "react-router";
import { OBContext } from "~/contexts/ObContext";
import { ZgwContext } from "~/modules/zgw/contexts/ZgwContext";
import { useCatalogi } from "~/modules/zgw/hooks/useCatalogi";
import { useService } from "~/modules/zgw/hooks/useService";

/**
 * This component serves as the entry point for the React app and renders the main UI structure.
 */
function Module() {
  const { user } = useContext(OBContext);
  const { service } = useService(user);
  const { catalogiChoices } = useCatalogi(service);

  return (
    <ZgwContext.Provider value={{ catalogiChoices }}>
      <Outlet />
    </ZgwContext.Provider>
  );
}
export default Module;
