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
  useAlert,
  useFormDialog,
} from "@maykin-ui/admin-ui";
import { invariant } from "@maykin-ui/client-common/assert";
import {
  DragEvent,
  DragEventHandler,
  JSX,
  MouseEventHandler,
  useId,
  useMemo,
  useRef,
  useState,
} from "react";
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

      <ContentElementList
        contentElements={result.contentElementen}
        formId={formId}
      />

      <Toolbar pad="h">
        <Button
          variant="primary"
          onClick={() => submitAction({ type: "ADD_CONTENT_ELEMENT" })}
        >
          <Solid.PlusIcon />
          Voeg contenblok toe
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

const SORT_CONTENT_ELEMENT_MIME = "application/x-sort-content-element" as const;
const SORT_CONTENT_ELEMENT_TYPE = "SORT_CONTENT_ELEMENT" as const;

type ContentElementDragPayload = {
  type: typeof SORT_CONTENT_ELEMENT_TYPE;
  uuid: string;
};

type ContentElementListProps = {
  contentElements: ContentElement[];
  formId: string;
};

/**
 * ContentElementList creates a list of ContentElementEditor components for the given content elements.
 * Each ContentElementEditor represents an individual content element.
 *
 * @param props - Object containing required properties:
 *      - contentElements: An array of ContentElement objects.
 *      - formId: A unique identifier for the form to which these content elements belong.
 *
 * @returns A JSX element
 */
function ContentElementList({
  contentElements,
  formId,
}: ContentElementListProps) {
  const yRef = useRef<number | undefined>(undefined);
  const submitAction = useSubmitAction<ProducttypeAction>();

  /**
   * onDragOver event handler for sortable elements.
   * This function checks if the dragged element is of type
   * SORT_CONTENT_ELEMENT_MIME,  calculates position and direction based on the
   * event object (e), and draws a placeholder accordingly.
   *
   * It also stores the current y-coordinate of the client for further
   * comparisons.
   *
   * @param e - DragEvent representing the drag over event.
   */
  const handleDragOver: DragEventHandler = (e) => {
    if (!e.dataTransfer.types.includes(SORT_CONTENT_ELEMENT_MIME)) return;

    e.preventDefault();

    const maybeDraggedElement = e.target;
    const listElement = e.currentTarget;
    invariant(maybeDraggedElement instanceof HTMLElement);
    invariant(listElement instanceof HTMLDivElement);

    const position = getPositionByDragEvent(e);
    const direction = e.clientY < (yRef.current || 0) ? "top" : "bottom";
    drawPlaceholder(listElement, position, direction);

    if (yRef.current === undefined) {
      yRef.current = e.clientY;
    }
  };

  /**
   * onDragEnd event handler for sortable elements.
   * This function removes the placeholder accordingly and clears current
   * y-coordinate.
   *
   * @param e - DragEvent representing the drag over event.
   */
  const handleDragEnd: DragEventHandler = (e) => {
    if (!e.dataTransfer.types.includes(SORT_CONTENT_ELEMENT_MIME)) return;

    const listElement = e.currentTarget;
    invariant(listElement instanceof HTMLDivElement);
    removePlaceholder(listElement);

    yRef.current = undefined;
  };

  const onDrop: DragEventHandler = (e) => {
    if (!e.dataTransfer.types.includes(SORT_CONTENT_ELEMENT_MIME)) return;
    const data = JSON.parse(e.dataTransfer.getData(SORT_CONTENT_ELEMENT_MIME));
    invariant(typeof data.uuid === "string");

    const position = getPositionByDragEvent(e);
    submitAction({
      type: "SORT_CONTENT_ELEMENT",
      payload: { uuid: data.uuid, index: position },
    });
  };

  /**
   * Function to draw a placeholder highlight on a specific node with top or
   * bottom border, depending on the provided direction.
   *
   * @param node - The HTML element that will receive the highlighted placeholder.
   * @param position - The zero-based index of the child node to be highlighted within the provided `node`.
   * @param direction - Defines whether to draw the border on top ("top") or bottom ("bottom") of the highlighted node.
   */
  const drawPlaceholder = (
    node: HTMLElement,
    position: number,
    direction: "top" | "bottom",
  ) => {
    removePlaceholder(node);

    const children = [...node.children];
    const highlightTarget = children[position];
    invariant(highlightTarget instanceof HTMLDivElement);

    if (direction === "top") {
      highlightTarget.style.setProperty(
        "border-top",
        "2px dotted var(--theme-brand-primary-default",
      );
    } else {
      highlightTarget.style.setProperty(
        "border-bottom",
        "2px dotted var(--theme-brand-primary-default",
      );
    }
  };

  /**
   * Function to remove 'border-top' and 'border-bottom' styles from all child
   * nodes (assumed to be HTMLDivElements) of the provided HTMLElement node.
   *
   * @param node - The parent HTML element whose children's border styles are to be modified.
   */
  const removePlaceholder = (node: HTMLElement) => {
    [...node.children].forEach((c) => {
      invariant(c instanceof HTMLDivElement);
      c.style.removeProperty("border-top");
      c.style.removeProperty("border-bottom");
    });
  };

  /**
   * Function that calculates the order index of an element within its parent
   * based on a drag event y-coordinate.
   *
   * @param event - The drag event object containing the currentTarget and clientY properties.
   * @returns 0-indexed position if found, null otherwise.
   */
  const getPositionByDragEvent = ({
    currentTarget,
    clientY,
  }: DragEvent<Element>): number => {
    invariant(currentTarget instanceof HTMLDivElement);

    const children = [...currentTarget.children];

    const positions = children.map(
      (c) => c.getBoundingClientRect().y + c.clientHeight,
    );
    const index = positions.findIndex((p) => clientY < p);
    const position = index > -1 ? index : children.length - 1;
    invariant(position < children.length);

    return position;
  };

  const contentElementEditors = useMemo<JSX.Element[]>(
    () =>
      contentElements.map((c) => (
        <ContentElementEditor
          key={c.uuid}
          formId={formId}
          contentElement={c}
          listLength={contentElements.length}
        />
      )),
    [contentElements],
  );

  return (
    <div onDragOver={handleDragOver} onDragEnd={handleDragEnd} onDrop={onDrop}>
      {contentElementEditors}
    </div>
  );
}

type ContentElementEditorProps = {
  formId: string;
  contentElement: ContentElement;
  listLength: number;
};

/**
 * A React component for editing a content element within a form.
 *
 * @param props - Object containing required properties:
 *      - contentElement: A ContentElement object.
 *      - formId: A unique identifier for the form to which these content elements belong.
 *      - listLength: Number of content editors in the list.
 *
 * @returns A JSX element
 */
function ContentElementEditor({
  contentElement,
  formId,
  listLength,
}: ContentElementEditorProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const alert = useAlert();
  const formDialog = useFormDialog<{ position: number }>();
  const submitAction = useSubmitAction<ProducttypeAction>();

  /**
   * Event handler for the drag start event on a content element.
   * This method prepares the data transfer with a payload containing the type
   * and UUID of the dragged content element,
   *
   * adds the "dragging" class to the current target (the element that triggered the event).
   *
   * @param  e - The drag start event object.
   */
  const handleDragStart: DragEventHandler = (e) => {
    const payload: ContentElementDragPayload = {
      type: SORT_CONTENT_ELEMENT_TYPE,
      uuid: contentElement.uuid,
    };
    e.dataTransfer.setData(SORT_CONTENT_ELEMENT_MIME, JSON.stringify(payload));

    e.currentTarget.classList.add("dragging");
  };

  /**
   * Handle the 'end' event of a drag operation.
   * This function removes the "dragging" class from the element that triggered
   * the event.
   *
   * @param e - The DragEvent object containing information about the drag operation.
   */
  const handleDragEnd: DragEventHandler = (e) => {
    e.currentTarget.classList.remove("dragging");
  };

  /**
   * Handle the 'click' event of a the sort ellipsis button.
   * This function prompts the user for a new position of the editor.
   */
  const handleSortClick: MouseEventHandler = () => {
    formDialog(
      "Wijzig sortering",
      "Geeft de nieuw positie op voor dit contentblok",
      [{ name: "position", type: "number" }],
      "Sorteren",
      "Annuleren",
      ({ position }) => {
        invariant(typeof position === "number");
        invariant(Number.isInteger(position));

        if (position < 1 || position > listLength) {
          requestAnimationFrame(() => {
            alert(
              "Foutmelding!",
              `Geeft een waarde tussen 0 en ${listLength} op!`,
              "OK",
            );
          });
          return;
        }

        const index = position - 1;
        submitAction({
          type: "SORT_CONTENT_ELEMENT",
          payload: { uuid: contentElement.uuid, index },
        });
      },
      undefined,
      undefined,
      { useTypedResults: true },
    );
  };

  return (
    <Body>
      <Grid>
        <Column span={12}>
          <Toolbar
            draggable="true"
            onDragStart={handleDragStart}
            onDragEnd={handleDragEnd}
            pad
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
                "aria-label": "Verwijder contentblok",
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
              {
                componentType: "button",
                "aria-label": "Sorteer contentblok",
                children: <Solid.EllipsisVerticalIcon />,
                variant: "transparent",
                onClick: handleSortClick,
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
