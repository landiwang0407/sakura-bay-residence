// 过滤噪声，两个慢周期叠成不规则的拍岸声。所有节点均在设备本地创建。
let context:AudioContext|undefined
export async function waves(){
  if(!context){
    const c=context=new AudioContext()
    const noise=c.createBuffer(1,8*c.sampleRate,c.sampleRate)
    const samples=noise.getChannelData(0)
    for(let i=0;i<samples.length;i++)samples[i]=Math.random()*2-1
    const source=c.createBufferSource()
    source.buffer=noise
    source.loop=true
    const filter=c.createBiquadFilter()
    filter.type='lowpass'
    filter.frequency.value=920
    const swell=c.createGain()
    swell.gain.value=.093
    for(const rate of [.124,.193]){
      const lfo=c.createOscillator(),g=c.createGain()
      lfo.frequency.value=rate
      g.gain.value=.038
      lfo.connect(g).connect(swell.gain)
      lfo.start()
    }
    source.connect(filter).connect(swell).connect(c.destination)
    source.start()
  }else if(context.state==='running'){await context.suspend();return false}
  await context.resume()
  return true
}
