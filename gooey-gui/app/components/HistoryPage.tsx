import "./HomePage/HomePage.css";

import { useEffect, useRef } from "react";
import { Link } from "@remix-run/react";

import { HistoryWorkflowCard } from "./HomePage/workflows";
import type { CustomComponentProps } from "~/components";
import type {
  HistoryPageProps,
  SurfaceTabData,
} from "@gooey-types/history_page_props";

export function HistoryPage({
  title,
  surface_tabs,
  cards,
  load_more_href,
  empty_message,
}: CustomComponentProps & HistoryPageProps) {
  return (
    <div className="container-xxl my-4">
      <h1 className="mb-4">{title}</h1>

      <SurfaceSelector tabs={surface_tabs} />

      {cards.length === 0 ? (
        <p className="text-muted">
          {empty_message ?? "Nothing here yet — your runs will show up here."}
        </p>
      ) : (
        <div className="row row-cols-2 row-cols-md-3 row-cols-lg-4 g-3 d-flex align-items-stretch">
          {cards.map((card, i) => (
            <div key={`${card.href}-${i}`} className="col">
              <HistoryWorkflowCard card={card} />
            </div>
          ))}
        </div>
      )}

      {load_more_href && (
        <div className="d-flex justify-content-center mt-5">
          <a href={load_more_href} className="btn btn-theme">
            Load more
          </a>
        </div>
      )}
    </div>
  );
}

function SurfaceSelector({ tabs }: { tabs: SurfaceTabData[] }) {
  const activeRef = useRef<HTMLAnchorElement>(null);
  const activeId = tabs.find((tab) => tab.active)?.id;
  // keep the active tab in view on initial load (deep links) and after
  // client-side navigation between surfaces (component stays mounted, so this
  // re-runs when the active surface changes).
  useEffect(() => {
    activeRef.current?.scrollIntoView({ inline: "nearest", block: "nearest" });
  }, [activeId]);

  if (tabs.length === 0) return null;
  return (
    <div className="overflow-auto mb-4 workflow-tab-scroll">
      <div className="d-inline-flex p-1 rounded-pill gap-1 align-items-center bg-light">
        {tabs.map((tab) => (
          <Link
            key={tab.id}
            ref={tab.active ? activeRef : undefined}
            to={tab.href}
            className={
              "btn rounded-pill px-3 py-2 border-0 d-flex align-items-center gap-2 text-body text-decoration-none text-nowrap flex-shrink-0 workflow-tab-pill " +
              (tab.active ? "bg-white active" : "bg-transparent")
            }
          >
            {tab.icon && (
              <span dangerouslySetInnerHTML={{ __html: tab.icon }} />
            )}
            {tab.title}
          </Link>
        ))}
      </div>
    </div>
  );
}
