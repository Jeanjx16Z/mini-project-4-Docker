import { useEffect, useState } from "react"
import {
  AssistantRuntimeProvider,
  Suggestions,
  useAui,
  useLocalRuntime,
} from "@assistant-ui/react"
import { Thread } from "@/components/assistant-ui/elements/thread.aui"
import { DebugPanel } from "@/components/kuliner/debug-panel"
import { Header } from "@/components/kuliner/header"
import { Indicator, Welcome } from "@/components/kuliner/thread-parts"
import { adapterKuliner } from "@/lib/adapter"

const SARAN = [
  { title: "Sarapan", label: "di Jakarta Pusat", prompt: "Rekomendasi sarapan di Jakarta Pusat" },
  { title: "Oleh-oleh", label: "khas Bogor yang halal", prompt: "Oleh-oleh khas Bogor yang halal dong" },
  { title: "Makan murah", label: "di Depok", prompt: "Lagi laper di sekitar Depok, budget murah, ada ide?" },
  { title: "Seafood", label: "untuk malam hari", prompt: "Rekomendasi seafood untuk makan malam di Jakarta" },
  { title: "Nongkrong", label: "di Jakarta Selatan", prompt: "Tempat nongkrong dan ngopi di Jakarta Selatan" },
  { title: "Kuliner Betawi", label: "di Jakarta", prompt: "Kuliner khas Betawi di Jakarta" },
]

export default function App() {
  const runtime = useLocalRuntime(adapterKuliner)
  const aui = useAui({ suggestions: Suggestions(SARAN) })
  const [debugTerbuka, setDebugTerbuka] = useState(false)

  // Tautan Google Maps dibuka di tab baru agar sesi chat tidak hilang
  useEffect(() => {
    const buka = (ev: MouseEvent) => {
      const a = (ev.target as HTMLElement).closest("a")
      if (a && a.href.startsWith("http") && !a.target) {
        ev.preventDefault()
        window.open(a.href, "_blank", "noopener,noreferrer")
      }
    }
    document.addEventListener("click", buka)
    return () => document.removeEventListener("click", buka)
  }, [])

  return (
    <AssistantRuntimeProvider aui={aui} runtime={runtime}>
      <div className="flex h-dvh flex-col">
        <Header
          debugAktif={debugTerbuka}
          onToggleDebug={() => setDebugTerbuka((v) => !v)}
        />
        <main className="min-h-0 flex-1">
          <Thread components={{ Welcome, Indicator }} />
        </main>
      </div>
      {debugTerbuka && <DebugPanel onClose={() => setDebugTerbuka(false)} />}
    </AssistantRuntimeProvider>
  )
}