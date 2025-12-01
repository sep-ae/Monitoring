import express from 'express'
import pino from 'pino'
import qrcode from 'qrcode'
import cors from 'cors'
import bodyParser from 'body-parser'
import dotenv from 'dotenv'
import { Boom } from '@hapi/boom'
import makeWASocket, {
  useMultiFileAuthState,
  Browsers,
  DisconnectReason
} from '@whiskeysockets/baileys'
import fs from 'fs'

dotenv.config()

const app = express()
app.use(cors())
app.use(bodyParser.json())

const PORT = process.env.PORT || 3000
const SECRET_KEY = process.env.WA_SECRET_KEY || 'defaultsecret'
const BROWSER_NAME = process.env.BROWSER_NAME || 'Chrome'

let sock
let qrCodeData = null
let isConnected = false
let reconnecting = false

async function startSock() {
  const { state, saveCreds } = await useMultiFileAuthState('auth')

  sock = makeWASocket({
    auth: state,
    logger: pino({ level: 'silent' }),
    browser: Browsers.macOS(BROWSER_NAME),
    markOnlineOnConnect: false,
    syncFullHistory: false,
    getMessage: async () => ({})
  })

  sock.ev.on('creds.update', saveCreds)

  sock.ev.on('connection.update', async (update) => {
    const { connection, qr, lastDisconnect } = update

    if (qr) {
      qrCodeData = await qrcode.toDataURL(qr)
    }

    if (connection === 'open') {
      isConnected = true
      reconnecting = false
      qrCodeData = null
      console.log('[WA] Connected!')
    }

    if (connection === 'close') {
      isConnected = false
      const reason = new Boom(lastDisconnect?.error)?.output?.statusCode

      switch (reason) {
        case DisconnectReason.badSession:
        case DisconnectReason.loggedOut:
          console.log('[WA] Session expired, deleting...')
          fs.rmSync('./auth', { recursive: true, force: true })
          return startSock()

        case DisconnectReason.connectionClosed:
        case DisconnectReason.connectionLost:
        case DisconnectReason.restartRequired:
          return reconnect()

        default:
          reconnect()
      }
    }
  })
}

function reconnect() {
  if (!reconnecting) {
    reconnecting = true
    console.log('[WA] Reconnecting in 5s...')
    setTimeout(() => {
      reconnecting = false
      startSock()
    }, 5000)
  }
}

startSock()

app.get('/qr', (req, res) => {
  res.json({
    success: true,
    connected: isConnected,
    qr: qrCodeData
  })
})

app.get('/refresh', async (req, res) => {
  try {
    fs.rmSync('./auth', { recursive: true, force: true })
    await startSock()
    res.json({ success: true, message: 'QR baru dibuat.' })
  } catch (err) {
    res.status(500).json({ success: false, error: err.message })
  }
})

app.get('/status', (req, res) => {
  res.json({
    success: true,
    connected: isConnected
  })
})

app.post('/send', async (req, res) => {
  const { to, message, secret } = req.body

  console.log("📩 Incoming SEND:", req.body)   // <--- tambahkan LOG

  try {
    if (secret !== SECRET_KEY) {
      console.log("❌ SECRET KEY SALAH!")
      return res.status(401).json({ success: false, error: 'Unauthorized' })
    }

    if (!isConnected) {
      console.log("❌ WhatsApp belum konek")
      throw new Error('Belum terkoneksi ke WhatsApp')
    }

    const jid = `${to}@s.whatsapp.net`
    console.log("➡️ Sending to:", jid)

    await sock.sendMessage(jid, { text: message })

    console.log("✅ Terkirim:", jid)

    res.json({
      success: true,
      sent_to: to,
      message
    })

  } catch (err) {
    console.log("🔥 SEND ERROR:", err)   // <---- LOG LENGKAP (penting!)
    res.status(500).json({ success: false, error: err.message })
  }
})


app.listen(PORT, () => {
  console.log(`WA Gateway running on port ${PORT}`)
})
