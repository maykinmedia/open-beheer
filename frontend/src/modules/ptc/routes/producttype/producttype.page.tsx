import {
  Body,
  Button,
  CardBaseTemplate,
  Column,
  Form,
  FormControl,
  Grid,
  Solid,
  Toolbar,
} from "@maykin-ui/admin-ui";
import { JSX, useId, useMemo, useState } from "react";
import { useLoaderData } from "react-router";
import { useBreadcrumbItems } from "~/hooks/useBreadcrumbItems";
import { useSubmitAction } from "~/hooks/useSubmitAction";
import { ContentElement, ProductTypeDetail } from "~/types";

import { ProducttypeAction, producttypeLoader } from "./";
import "./producttype.style.css";

export type EditableProducttype = Pick<
  ProductTypeDetail,
  "uuid" | "samenvatting" | "interneOpmerkingen"
>;

/**
 * Producttype page
 */
export function ProducttypePage() {
  const formId = useId();
  const { result } = useLoaderData<typeof producttypeLoader>();
  const breadcrumbItems = useBreadcrumbItems();
  const submitAction = useSubmitAction<ProducttypeAction>();

  const contentElements = useMemo<JSX.Element[]>(
    () =>
      result.contentElementen.map((c) => (
        <ContentElementEditor key={c.uuid} formId={formId} contentElement={c} />
      )),
    [result],
  );

  return (
    <CardBaseTemplate breadcrumbItems={breadcrumbItems}>
      <Body fullHeight>
        <Grid>
          <Column span={8}>
            <FormControl
              form={formId}
              label="Samenvatting"
              name="samenvatting"
              type="textarea"
              value={result.samenvatting}
            />
          </Column>
          <Column span={4}>
            <FormControl
              form={formId}
              helptext="Voeg hier informatie toe die relevant is. Deze informatie is alleen voor intern."
              label="Interne opmerkingen"
              name="interneOpmerkingen"
              type="textarea"
              value={result.interneOpmerkingen}
            />
          </Column>
        </Grid>
      </Body>

      {contentElements}

      <Toolbar pad="h">
        <Button
          variant="primary"
          onClick={() => submitAction({ type: "ADD_CONTENT_ELEMENT" })}
        >
          <Solid.PlusIcon />
          Voeg cntentblok toe
        </Button>
      </Toolbar>

      <Form<EditableProducttype>
        id={formId}
        showActions={false}
        showRequiredExplanation={false}
        useTypedResults
        onSubmit={(_, data) => submitAction({ type: "SAVE", payload: data })}
      >
        <input type="hidden" name="uuid" value={result.uuid} />

        <Toolbar align="end" pad variant="transparent" sticky="bottom">
          <Button variant="primary" type="submit">
            Verzenden
          </Button>
        </Toolbar>
      </Form>
    </CardBaseTemplate>
  );
}

type ContentElementEditorProps = {
  formId: string;
  contentElement: ContentElement;
};

function ContentElementEditor({
  formId,
  contentElement,
}: ContentElementEditorProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const submitAction = useSubmitAction<ProducttypeAction>();

  return (
    <Body>
      <Grid>
        <Column span={12}>
          <Toolbar
            variant="alt"
            items={[
              {
                componentType: "button",
                align: "start",
                children: (
                  <>
                    <Solid.ChevronDownIcon flipX={isExpanded} />
                    Contentblok
                  </>
                ),
                // justify: true,
                size: "md",
                variant: "transparent",
                onClick: () => setIsExpanded(!isExpanded),
              },
              "spacer",
              {
                componentType: "button",
                "aria-label": "Content element",
                children: <Solid.TrashIcon></Solid.TrashIcon>,
                variant: "transparent",
                onClick: () =>
                  submitAction({
                    type: "DELETE_CONTENT_ELEMENT",
                    payload: {
                      uuid: contentElement.uuid,
                    },
                  }),
              },
            ]}
          ></Toolbar>
        </Column>

        {isExpanded ? (
          <>
            <Column span={8}>
              <FormControl
                form={formId}
                label="Indeling content"
                name={`contentElementen.${contentElement.uuid}.content`}
                type="textarea"
                value={contentElement.content}
              />
            </Column>

            <Column span={4}>
              <FormControl
                form={formId}
                helptext="Voeg hier informatie toe die relevant is voor collega’s wanneer een
inwoner vragen heeft over deze content."
                label="Aanvullende informatie"
                name={`contentElementen.${contentElement.uuid}.aanvullendeInformatie`}
                type="textarea"
                value={contentElement.aanvullendeInformatie}
              ></FormControl>
            </Column>
          </>
        ) : null}
      </Grid>
    </Body>
  );
}
