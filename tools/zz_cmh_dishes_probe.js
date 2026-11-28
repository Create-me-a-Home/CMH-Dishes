// Test-only probe, never shipped.
let cmhReadyAt = 0
let cmhReadyDone = false
let cmhTry = (label, fn) => { try { fn() } catch (e) { if (!cmhReadyDone) console.info(`CMHREADY ${label} ${e}`) } }
ClientEvents.tick(event => {
  if (!Client.player) return
  if (!cmhReadyAt) cmhReadyAt = Date.now()
  if (Date.now() - cmhReadyAt < 40000) return
  let p = Client.player
  cmhTry('screen', () => { if (Client.screen != null) Client.setScreen(null) })
  cmhTry('hud', () => { Client.options.hideGui = true })
  cmhTry('yaw', () => p.setYRot(0))
  cmhTry('pitch', () => p.setXRot(50))
  if (!cmhReadyDone) { cmhReadyDone = true; console.info('CMHREADY') }
})
let cmhShotDone = false
ClientEvents.tick(event => {
  if (cmhShotDone || !cmhReadyDone || Date.now() - cmhReadyAt < 75000) return
  cmhShotDone = true
  cmhTry('shot', () => {
    let Screenshot = Java.loadClass('net.minecraft.client.Screenshot')
    Screenshot.grab(Client.gameDirectory, 'cmh_dishes.png', Client.getMainRenderTarget(), msg => console.info('CMHSHOT ' + msg.getString()))
  })
})
// Test-only: report which screen is open while no world is loaded.
let cmhScreenLogAt = 0
ClientEvents.tick(event => {
  if (Client.player || Date.now() - cmhScreenLogAt < 10000) return
  cmhScreenLogAt = Date.now()
  cmhTry('screenlog', () => console.info('CMHSCREEN ' + (Client.screen == null ? 'none' : Client.screen.getClass().getName() + ' | ' + Client.screen.getTitle().getString())))
})
