import { H2, Hr, Sidebar, Toolbar } from "@maykin-ui/admin-ui";
import { strip } from "@maykin-ui/client-common";
import { useNavigate } from "react-router";
import { useCurrentMatch } from "~/hooks/useCurrentMatch.ts";

export function PtcSidebar() {
  const navigate = useNavigate();

  const currentMatch = useCurrentMatch();
  const namespace = strip(currentMatch.pathname, "/").split("/")[0];

  return (
    <Sidebar expandable={true}>
      <Toolbar
        align="space-between"
        direction="vertical"
        pad={true}
        items={[
          <H2 key="product-name">Open Beheer (PTC)</H2>,
          <Hr key="hr" margin="xs" />,
          {
            componentType: "button",

            active: currentMatch.pathname.startsWith(
              `/${namespace}/producttypen`,
            ),
            align: "start",
            children: "Producttypen",
            onClick: () => {
              navigate(`/${namespace}/producttypen`);
            },
          },
        ]}
        variant="transparent"
      />
    </Sidebar>
  );
}
