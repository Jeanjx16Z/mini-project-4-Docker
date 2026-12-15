import { useEffect, useState } from "react"
import { MoonIcon, SearchIcon, SunIcon, UtensilsCrossedIcon } from "lucide-react"
import { Button } from "@/components/ui/button"

interface HeaderProps {
  debugAktif: boolean
  onToggleDebug: () => void
}

export function Header({ debugAktif, onToggleDebug }: HeaderProps) {
  const [gelap, setGelap] = useState(false)

  // Sinkronkan kelas "dark" pada <html> dengan pilihan tema
  useEffect(() => {
    document.documentElement.classList.toggle("dark", gelap)
  }, [gelap])

  return (
    <header className="border-border bg-background/80 sticky top-0 z-10 flex items-center justify-between border-b px-4 py-3 backdrop-blur">
      <div className="flex items-center gap-3">
        <div className="bg-primary text-primary-foreground flex size-10 items-center justify-center rounded-2xl shadow-sm">
          <UtensilsCrossedIcon className="size-5" aria-hidden />
        </div>
        <div className="leading-tight">
          <h1 className="font-heading text-lg font-semibold tracking-tight">
            Makan Apa Hari Ini?
          </h1>
          <p className="text-muted-foreground text-xs">Asisten kuliner Jabodetabek</p>
        </div>
      </div>
      <div className="flex items-center gap-1">
        <Button
          variant={debugAktif ? "secondary" : "ghost"}
          size="sm"
          onClick={onToggleDebug}
          aria-pressed={debugAktif}
          className="gap-1.5 rounded-full"
        >
          <SearchIcon className="size-4" aria-hidden />
          Lihat proses
        </Button>
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setGelap((v) => !v)}
          aria-label={gelap ? "Ganti ke tema terang" : "Ganti ke tema gelap"}
          className="rounded-full"
        >
          {gelap ? <SunIcon className="size-4" /> : <MoonIcon className="size-4" />}
        </Button>
      </div>
    </header>
  )
}