import { Drawer } from "@/design/primitives/Drawer";
import { Skeleton } from "@/design/primitives/Skeleton";
import { useSourceItem } from "@/features/workspace/useWorkspace";

export function EvidenceDrawer({ itemId, onClose }: { itemId: string | null; onClose: () => void }) {
  const { data, isLoading } = useSourceItem(itemId);

  return (
    <Drawer open={Boolean(itemId)} onClose={onClose} title="Evidence">
      {isLoading && (
        <div className="flex flex-col gap-3">
          <Skeleton className="h-4 w-2/3" />
          <Skeleton className="h-24 w-full" />
        </div>
      )}
      {data && (
        <div className="animate-px-fade-in flex flex-col gap-3">
          <span className="inline-flex w-fit items-center rounded-full border border-hairline bg-white/[0.03] px-2.5 py-0.5 text-xs capitalize text-text-secondary">
            {data.kind}
          </span>
          <h3 className="font-brief text-lg leading-snug text-text-primary">{data.title}</h3>
          <p className="text-xs text-text-tertiary">
            {new Date(data.occurred_at).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" })}
          </p>
          {data.body && (
            <p className="whitespace-pre-wrap rounded-control border border-hairline bg-white/[0.02] p-3.5 font-brief text-sm leading-relaxed text-text-primary">
              {data.body}
            </p>
          )}
        </div>
      )}
    </Drawer>
  );
}
