import type { FC } from "react"
import { Loader2Icon, MapPinIcon, UtensilsCrossedIcon } from "lucide-react"

/** Layar sambutan saat percakapan masih kosong. */
export const Welcome: FC = () => (
  <div className="mb-8 flex flex-col items-center px-2 text-center">
    <div className="bg-primary/10 text-primary mb-4 flex size-16 items-center justify-center rounded-3xl">
      <UtensilsCrossedIcon className="size-8" aria-hidden />
    </div>
    <h2 className="font-heading text-3xl font-semibold tracking-tight">
      Lagi pengin makan apa?
    </h2>
    <p className="text-muted-foreground mt-2 max-w-md text-sm leading-relaxed">
      Ceritakan selera, budget, dan lokasimu. Nama tempat hanya berasal dari data
      kurasi, jadi tidak ada alamat karangan.
    </p>
    <p className="text-muted-foreground mt-3 inline-flex items-center gap-1.5 text-xs">
      <MapPinIcon className="size-3.5" aria-hidden />
      Jakarta · Bogor · Depok · Tangerang · Bekasi
    </p>
  </div>
)

/** Indikator saat asisten menunggu jawaban. */
export const Indicator: FC = () => (
  <span
    className="text-muted-foreground inline-flex items-center gap-2 text-sm"
    role="status"
  >
    <Loader2Icon className="size-4 animate-spin motion-reduce:animate-none" aria-hidden />
    Sedang mencari kuliner…
  </span>
)