import {
  Body,
  Button,
  CardBaseTemplate,
  Column,
  Form,
  FormControl,
  Grid,
  Toolbar,
} from "@maykin-ui/admin-ui";
import { FormEvent, useCallback, useId } from "react";
import { useLoaderData } from "react-router";
import { useBreadcrumbItems } from "~/hooks/useBreadcrumbItems";
import { useSubmitAction } from "~/hooks/useSubmitAction";
import { ProductTypeDetail } from "~/types";

import { ProducttypeAction, producttypeLoader } from "./";
import "./ProducttypePage.css";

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

  const handleSubmit = useCallback(
    (_: FormEvent<HTMLFormElement>, data: EditableProducttype) => {
      submitAction({ type: "SAVE", payload: data });
    },
    [],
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
              label="Interne opmerkingen"
              name="interneOpmerkingen"
              type="textarea"
              value={result.interneOpmerkingen}
            />
          </Column>
        </Grid>
      </Body>

      <Form<EditableProducttype>
        id={formId}
        showActions={false}
        showRequiredExplanation={false}
        useTypedResults
        onSubmit={handleSubmit}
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
