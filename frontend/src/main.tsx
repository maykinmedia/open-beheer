import { ModalService } from "@maykin-ui/admin-ui";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { RouterProvider, createBrowserRouter } from "react-router";

import "./main.css";

async function main() {
  const routes = await import("~/routes").then(({ getRoutes }) => getRoutes());

  console.log(routes);

  const router = createBrowserRouter(routes);

  const root = document.getElementById("root") as HTMLElement;

  createRoot(root).render(
    <StrictMode>
      <ModalService>
        <RouterProvider router={router} />
      </ModalService>
    </StrictMode>,
  );
}

await main();
