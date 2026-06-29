import { motion } from 'framer-motion'

export default function Loader({ text }) {
  return (
    <div className="flex items-center gap-3">
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
        className="h-5 w-5 rounded-full border-2 border-cyan-400/50 border-t-cyan-300"
      />
      <div className="text-sm text-zinc-300">{text || 'Loading...'}</div>
    </div>
  )
}

