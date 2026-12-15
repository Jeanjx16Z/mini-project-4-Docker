import { WrenchIcon, XIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useDebug, type EntriDebug } from "@/lib/debug-store"

interface HasilTool {
  jumlah?: number
  hasil?: { nama: string; area?: string; harga?: string }[]
  pesan?: string
}

/** Ringkas hasil tool bila berupa JSON yang dikenal; jika tidak, tampilkan apa adanya. */
function RingkasHasil({ teks }: { teks: string | null }) {
  if (!teks) return <p className="text-muted-foreground text-xs">Tidak ada hasil.</p>
  try {
    const data = JSON.parse(teks) as HasilTool
    return (
      <div className="text-xs">
        <p className="mb-1 font-medium">
          {data.jumlah ?? 0} data cocok{data.jumlah === 0 ? " (asisten harus abstain)" : ""}
        </p>
        <ul className="list-disc space-y-0.5 pl-4">
          {(data.hasil ?? []).map((h) => (
            <li key={h.nama}>
              {h.nama}
              {h.area ? `, ${h.area}` : ""}
              {h.harga ? ` (${h.harga})` : ""}
            </li>
          ))}
        </ul>
      </div>
    )
  } catch {
    return <pre className="overflow-x-auto text-xs whitespace-pre-wrap">{teks}</pre>
  }
}

function Entri({ e }: { e: EntriDebug }) {
  return (
    <article className="border-border bg-card rounded-xl border p-3 text-sm">
      <p className="font-medium">
        #{e.id} {e.pesan}
      </p>
      <p className="text-muted-foreground mb-2 text-xs">Model: {e.model}</p>
      {e.langkahTool.length === 0 ? (
        <p className="text-muted-foreground text-xs">
          Tidak ada tool dipanggil pada giliran ini.
        </p>
      ) : (
        e.langkahTool.map((l, i) => (
          <div key={i} className="bg-muted/60 mb-2 rounded-lg p-2">
            <p className="text-primary mb-1 flex items-center gap-1 text-xs font-semibold">
              <WrenchIcon className="size-3.5" aria-hidden />
              {l.nama}
            </p>
            <pre className="mb-2 overflow-x-auto text-xs">
              {JSON.stringify(l.argumen, null, 1)}
            </pre>
            <RingkasHasil teks={l.hasil} />
          </div>
        ))
      )}
      {e.responsMentah && (
        <details className="mt-1">
          <summary className="text-muted-foreground cursor-pointer text-xs">
            Respons mentah model
          </summary>
          <pre className="mt-1 max-h-48 overflow-auto text-xs whitespace-pre-wrap">
            {e.responsMentah}
          </pre>
        </details>
      )}
    </article>
  )
}

export function DebugPanel({ onClose }: { onClose: () => void }) {
  const daftar = useDebug()
  return (
    <aside
      className="border-border bg-background fixed inset-y-0 right-0 z-40 flex w-full max-w-md flex-col border-l shadow-xl"
      aria-label="Panel proses"
    >
      <div className="border-border flex items-center justify-between border-b px-4 py-3">
        <h2 className="font-heading text-base font-semibold">Proses di balik jawaban</h2>
        <Button variant="ghost" size="icon" onClick={onClose} aria-label="Tutup panel">
          <XIcon className="size-4" />
        </Button>
      </div>
      <div className="flex-1 space-y-3 overflow-y-auto p-4">
        {daftar.length === 0 ? (
          <p className="text-muted-foreground text-sm">
            Belum ada percakapan. Kirim pesan untuk melihat tool yang dipanggil dan
            hasil antaranya.
          </p>
        ) : (
          [...daftar].reverse().map((e) => <Entri key={e.id} e={e} />)
        )}
      </div>
    </aside>
  )
}