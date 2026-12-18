"""《九曲行》 · original score for the Yellow River handscroll.

D yu. A fourth calls across the headwaters, turns with the waterwheel
in compound time, then rises over the drums at Hukou. The lower flute
answers at the estuary. All voices and ambiences are synthesized here.
"""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
N = SR * 36
TAU = 2 * np.pi
rng = np.random.default_rng(707712)
clock = np.arange(N) / SR
score = np.zeros((N, 2))


def axis(sec):
    return np.arange(round(sec * SR)) / SR


def rise(x):
    a = np.clip(x, 0., 1.)
    return a * a * (3 - 2*a)


def gate(t, attack, release):
    return rise(t/attack) * rise((t[-1]-t)/release)


def tone(n):
    """Step zero is D3. Steps D F G A C form the yu pentatonic mode."""
    octave, i = divmod(n, 5)
    return 146.8324 * 2.**octave * (1., 6/5, 4/3, 3/2, 16/9)[i]


def wind(t, lo, hi):
    filt = butter(2, [lo, hi], btype='bandpass', fs=SR, output='sos')
    data = sosfilt(filt, rng.normal(size=t.size))
    return data / max(1e-8, np.std(data))


def place(start, audio, pan):
    i = round(start*SR)
    n = min(len(audio), N-i)
    a = (pan+1.) * np.pi / 4
    score[i:i+n, 0] += audio[:n] * np.cos(a)
    score[i:i+n, 1] += audio[:n] * np.sin(a)


def pluck(start, key, gain, bend=0., fan=False):
    """Low silk strings, including a light finger stop or a natural harmonic."""
    freq = tone(key)
    t = axis(4.25 if freq < 200 else 3.3)
    motion = rise((t-.196)/.342)
    yin = np.sin(TAU*(3.4*t+.23*t*t)) * rise((t-.49)/.52)
    cents = 6.7*np.exp(-32*t) + 100*bend*motion + bool(bend)*11.4*yin
    phi = TAU * freq * np.cumsum(2**(cents/1200)) / SR
    y = np.zeros_like(t)
    touch = rng.uniform(.126, .189)
    for h in range(1, 6 if fan else 15):
        ratio = h*np.sqrt(1+.000121*(h*h-1))
        a = np.sin(h*np.pi*touch)/(np.sin(np.pi*touch)*h**1.54)
        a *= 1+.31*np.exp(-((freq*h-403)/124)**2)
        decay = .61+.00184*freq+.133*h+.011*h*h
        if fan:
            decay *= .57
            if h > 1:
                a *= .14
        y += a * np.sin(ratio*phi + h*.18) * np.exp(-t*decay)
    y += .052*wind(t,1207,5020)*np.exp(-t*117)
    if bend:
        y += .009*wind(t,419,1881)*np.sin(motion*np.pi)
    place(start, gain*y*gate(t,.0031,.31), .187 if fan else -.287)


def pipa(start, key, gain, reverse=False):
    """Short fretted notes. Consecutive fingers strike at different points."""
    freq = tone(key)*2**rng.uniform(-.0019,.0019)
    t = axis(.94)
    ph = TAU*freq*(t+.000224*(1-np.exp(-48*t)))
    point = (.119 if reverse else .082) + rng.uniform(-.017,.014)
    y = np.zeros_like(ph)
    for h in range(1,13):
        partial = h*(1+.000093*(h*h-1))
        body = .81 + .62*np.exp(-((freq*h-1185)/569)**2)
        a = body*np.sin(h*np.pi*point)/(np.sin(np.pi*point)*h**1.37)
        y += a*np.sin(ph*partial+.094*h) * np.exp(-t*(4.8+.41*h+.068*h*h))
    y += .089*wind(t,1850,6890)*np.exp(-t*144)
    y += .163*np.cos(TAU*460*t)*np.exp(-t*49)
    place(start, gain*y*gate(t,.0017,.115), .318 if reverse else .232)


def roll(start, key, count, gain):
    for i in range(count):
        a = (.97,.74,.85,.63,1.03)[i%5]
        pipa(start+i*.056+rng.uniform(-.004,.004), key, a*gain, i%2)


def pipe(start, line, gain, dizi=False):
    """A single breath. Each pitch has a duration and, optionally, a
    tongue accent (0 for a slur). Quick finger turns stay connected.
    """
    t = axis(sum(event[1] for event in line))
    attack = .047 if dizi else .116
    release = min(.138 if dizi else .238, line[-1][1] * .65)
    env = gate(t, attack, release)
    note = np.full_like(t, np.log2(tone(line[0][0])))
    onset = np.exp(-t/attack)
    begin = line[0][1]
    for prev, event in zip(line, line[1:]):
        key, dur = event[:2]
        accent = event[2] if len(event)>2 else .27
        width = min(.044 if dizi else .087, .42*dur, .55*prev[1])
        # Tiny overlaps approximate the staggered lifting of fingers.
        s = t-begin
        note += np.log2(tone(key)/tone(prev[0]))*rise((s+.36*width)/width)
        env *= 1 - .68*accent*np.exp(-((s+.01)/.019)**2)
        onset += accent*np.exp(-((s-.026)/.033)**2)
        begin += dur
    pressure = wind(t,1.23,6.8)
    trill = np.sin(TAU*(4.49*t+.104*t*t) + .16*pressure)
    mod = (13 if dizi else 11)*trill*rise((t-.159)/.29) + 2.1*pressure
    mod -= 39*onset + 24*rise((t-t[-1]+release)/release)
    f = 2**(note + mod/1200.)
    ph = TAU*np.cumsum(f)/SR
    air = wind(t,860,3910)
    energy = .91+.067*np.sin(np.pi*t/t[-1])+.036*pressure+.096*onset
    pure = np.sin(ph)+.156*np.sin(2*ph+.37)+.097*np.sin(3*ph+.18)
    pure += .035*np.sin(4*ph+.72)+.02*np.sin(5*ph)
    if dizi:
        # The membrane gives the loud notes a little grain.
        buzz = .14*np.sin(2*ph+.46) + .111*np.sin(3*ph+.92)
        buzz += .062*np.sin(5*ph)+.033*np.sin(6*ph+.63)
        pure += buzz*(energy**3+.072*air)
    air *= .039+.048*onset+.019*(1-env)+.014*np.sin(ph)
    y = pure*env*energy*(440/f)**.32 + air*gate(t,attack*.61,release*.82)
    place(start, gain*y, -.083 if dizi else .041)


def wood(start, gain, pan):
    """Stick on the rim. The two sides answer at different pitches."""
    t = axis(.19)
    f = (772 + 97*pan)*rng.uniform(.97,1.03)
    a = TAU*t*f
    y = np.sin(a)*np.exp(-54*t)+.7*np.sin(a*1.37)*np.exp(-76*t)
    y += .45*wind(t,920,5700)*np.exp(-145*t)
    place(start,gain*y*gate(t,.001,.05),pan)


def riverbed(start, key, dur, gain):
    t = axis(dur)
    envelope = gate(t,.52,min(1.,dur*.5))
    for ch, detune in [(-.6,-.0024),(.61,.0021)]:
        a = TAU*tone(key)*t*(1+detune) + .021*np.sin(t*25+ch)
        y = np.sin(a)+.36*np.sin(2*a+.3)+.194*np.sin(3*a)+.085*np.sin(4*a+.19)
        place(start, gain*envelope*y*(.88+.12*np.sin(np.pi*t/dur)),ch)


def drum(start, gain, side=0.):
    t = axis(1.5)
    phase = TAU*((75.1+13*side)*t + 1.42*(1-np.exp(-24*t)))
    y = np.sin(phase)*np.exp(-t*5.9)
    for ratio, decay, amp in [(1.582,8.,.52),(2.19,11.,.32),(2.69,13.,.27),(3.35,16.,.13)]:
        y += amp*np.sin(ratio*phase)*np.exp(-t*decay)
    y += (.16*wind(t,143,510)+.064*wind(t,1150,4913))*np.exp(-t*82)
    place(start,gain*y*gate(t,.0019,.214),side*.23)


def bronze(start, key, gain):
    t = axis(6.)
    y = np.zeros_like(t)
    for ratio,amp in [(1.,1.),(1.505,.28),(2.008,.55),(2.85,.23),(4.17,.134),(5.11,.071)]:
        ph = TAU*tone(key)*ratio*t
        y += amp*np.sin(ph)*np.exp(-t*(.349+.154*ratio))
    place(start,gain*y*gate(t,.009,.78),.36)


def landscape():
    """The high wind subsides at Lanzhou. The river widens at the coast."""
    high = 1-rise((clock-3.5)/2.6)
    fall = rise((clock-15.3)/2.9)*(1-rise((clock-20.65)/2.23))
    mouth = rise((clock-29.7)/3.4)
    for ch in (0,1):
        gust = 1+.157*wind(clock,.28,1.84)
        breeze = wind(clock,162,437)*.0033 + wind(clock,748,1607)*.0014
        score[:,ch] += gust*breeze*(.22+high+.47*mouth)
        water = .0032*wind(clock,89,374)+.0023*wind(clock,425,1715)
        water += .00133*wind(clock,2370,4940)
        score[:,ch] += gust*water*(.42+3.44*fall+.67*mouth)
    for s, strength, dur in [(4.63,.009,1.48),(7.73,.008,1.06),(9.5,.009,1.29),
                             (16.4,.017,1.78),(18.56,.023,2.11),(20.2,.019,2.61),
                             (24.03,.011,1.82),(30.69,.011,2.68),(33.17,.014,2.61)]:
        t = axis(dur)
        env = gate(t,dur*.4,dur*.58)
        foam = .43*wind(t,92,364)+.21*wind(t,687,3785)
        for ch in [-1,1]:
            place(s,strength*env*foam*rise(.7+ch*(t/dur-.45)), ch*.82)


def compose():
    # 0–5  Headwaters. A free call up a fourth, then an octave of space.
    bronze(.084,-2,.021)
    pluck(.16,-5,.114)
    pluck(.494,-2,.068)
    pipe(.55,[(3,.37),(5,1.18),(6,.109,0),(5,.348,0),
              (3,.55,.66),(2,.28),(0,1.22)],.069)
    pluck(1.79,8,.033,fan=True)
    pluck(2.68,0,.061,2)
    pluck(3.42,-2,.086)
    pluck(4.26,2,.059)
    pipa(4.652,3,.042)
    pipa(4.832,4,.037,True)

    # 5–11  Lanzhou. Six spokes in each two-second turn of the wheel.
    for bar,(root,pattern) in enumerate([
            (-5,[0,3,5,3,2,3]), (-1,[2,4,7,4,3,2]), (-5,[0,3,6,5,3,4])]):
        s = 5 + 2*bar
        drum(s,.074,-.48)
        drum(s+.996,.048,.59)
        pluck(s,root,.107)
        pluck(s+1.016,pattern[3],.058)
        for j,key in enumerate(pattern):
            pipa(s+j/3+.011+rng.uniform(-.008,.008),key,
                 [.044,.026,.032,.043,.022,.029][j], j%2)
        wood(s+.671,.015,.37)
        wood(s+1.685,.014,-.29)
    pipe(4.66,[(8,.34),(10,.68,.67),(11,.092,.02),(10,.247,0),
               (8,.48,.8),(7,.174),(5,.328),(7,.65,.68),
               (8,.31),(7,.334,.43),(5,.63)],.078,True)
    pipe(8.96,[(6,.366),(7,.333),(8,.629,.69),(5,.563)],.075,True)

    # 11–17  The caravan. Straight eighths and alternating rim strokes
    # take over from the wheel. The flute leaves room for the plectrum.
    for bar,(root,keys) in enumerate([
            (-4,[6,8,9,8,6,5]), (-3,[7,8,10,8,7,4]), (-2,[3,5,7,8,9,10])]):
        s = 11+bar*2
        pluck(s,root,.107)
        pluck(s+.99,root+5,.081)
        for j,off in enumerate([0,.248,.506,.747,1.,1.493]):
            pipa(s+off,keys[j],[.071,.039,.049,.031,.056,.048][j],j%2)
        for j,off in enumerate([0,.484,.75,1.,1.494,1.75]):
            drum(s+off,[.09,.048,.039,.08,.06,.035][j],(-1)**(j+1)*.61)
        for j,off in enumerate([.255,.393,1.256,1.375]):
            wood(s+off,[.027,.017,.021,.014][j],(-1)**j*.41)
        if bar != 2:
            roll(s+1.535,keys[-1],7,.022)
    pipe(12.49,[(5,.25),(6,.256),(7,.696,.64),(5,.141),(4,.41),
                (3,.621,.46)],.061)
    for j,k in enumerate([5,7,8,9,10,11,12]):
        pipa(16.137+j*.115,k,.029+.004*j,j%2)
        drum(16.129+j*.115,.039+.008*j,(-1)**j*.81)

    # 17–22  Hukou. Wide drum pairs, the highest return of the call,
    # and a short roll interrupted by a single unison stroke.
    bronze(17,-2,.043)
    for bar,(root,keys,hits) in enumerate([
        (-5,[0,3,5,8],[(0,1),(.378,.64),(.5,.72),(.744,.42)]),
        (-1,[2,4,7,9],[(0,.86),(.251,.61),(.51,.8),(.879,.45)]),
        (-4,[1,3,6,8],[(0,1),(.374,.68),(.74,.74)]),
        (-3,[2,5,7,10],[(0,.94),(.249,.54),(.499,.73),(.746,.79)]),
        (-5,[0,3,5,8],[(0,.86),(.49,1.11)])]):
        s = 17+bar
        pluck(s,root,.121)
        for j,k in enumerate(keys):
            pipa(s+[.023,.235,.493,.748][j],k,[.064,.039,.056,.037][j],j%2)
        for j,(offset,amp) in enumerate(hits):
            drum(s+offset,.144*amp,-.59 if j%2==0 else .85)
            if amp>.74:
                drum(s+offset+.018,.066*amp,.93)
        if bar in (0,2):
            roll(s+.551,keys[3],7,.027)
    for j in range(8):
        drum(20.5+.119*j,.043+.007*j,(-1)**j*.83)
    pipe(16.73,[(8,.27),(10,.476,.91),(11,.103,.03),(10,.154,0),
                (8,.269,.62),(7,.375),(8,.125),(9,.492,.68),
                (8,.237),(10,.247,.69),(11,.237),(12,.253,.78),
                (13,.625,.92),(12,.118),(11,.24),(10,.28,.77),
                (8,.211),(10,.603,.74)],.107,True)

    # 22–28  Ferry below the tower. Lower register and a much wider beat.
    bronze(22.036,0,.031)
    for e in [(22.04,-5,.115),(22.38,-2,.063),(22.81,0,.065),
              (23.34,2,.058,2),(24.01,-4,.094),(24.68,1,.062),(25.32,3,.054),
              (26.02,-3,.102),(26.76,2,.067),(27.36,-2,.071)]:
        pluck(*e)
    for s,key in [(22.23,8),(23.74,7),(24.39,6),(25.08,5),(26.46,4),(27.76,3)]:
        pluck(s,key,.029,fan=True)
    pipe(22.49,[(3,.49),(5,.997,.53),(8,.649,.32),(6,.347),(5,.692,.67),
                (4,.312),(2,.67,.42),(3,.841)],.073)

    # 28–36  Sunset and estuary. The low fourth is answered just once.
    pluck(28.03,-5,.109)
    pluck(28.214,-2,.052)
    pluck(28.532,0,.067)
    pluck(29.68,4,.063,-2)
    pluck(30.64,2,.058)
    pluck(31.41,-2,.08)
    pipe(28.451,[(8,.691),(7,.38),(5,1.18),(3,.548),(2,.74)],.059)
    bronze(31.996,-2,.018)
    pluck(32.03,-5,.091)
    pluck(32.406,-2,.053)
    pluck(33.207,5,.031,fan=True)
    pipe(32.07,[(3,.478),(5,1.945,.36)],.054)
    pluck(34.02,0,.043)
    # Sustained open strings carry the bass through the changes of meter.
    for cue in [
        (.03,-5,5.41,.021),(1.64,-2,3.31,.012),(4.64,-5,2.97,.022),
        (6.67,-1,2.8,.016),(8.66,-5,2.86,.022),(10.68,-4,2.81,.018),
        (12.72,-3,2.71,.02),(14.76,-2,2.95,.024),(16.61,-5,2.05,.031),
        (17.65,-1,1.86,.023),(18.61,-4,2.12,.028),(19.62,-3,1.69,.025),
        (20.61,-5,3.91,.028),(23.61,-4,2.92,.018),(25.57,-3,2.42,.017),
        (26.95,-2,1.62,.016),(27.7,-5,3.24,.02),(30.16,-2,2.46,.016),
        (31.56,-5,4.23,.017)]:
        riverbed(*cue)


def render():
    compose()
    dry = score.copy()
    for c in [0,1]:
        for dt,g in [(.041,.106),(.098,.081),(.205,.062),(.337,.041)]:
            delay = round(SR*(dt+c*.008))
            score[delay:,c] += dry[:-delay,1-c]*g
        t = axis(3.43)
        tail = (.74*wind(t,138,1960)*np.exp(-2.34*t)+wind(t,630,4600)*np.exp(-3.88*t))
        tail *= rise((t-.043)/.076)
        tail *= .136 / np.linalg.norm(tail)
        score[:,c] += fftconvolve(dry.mean(axis=1),tail)[:N]
    landscape()
    # Preserve the initial drum transients and leave headroom for AAC.
    swell = 1 - .16*(1-rise((clock-3.4)/1.62)) - .11*rise((clock-22)/2.2)
    swell -= .09*rise((clock-29.3)/3)
    out = np.tanh(2.36 * score * (swell*gate(clock,.2,1.26))[:,None])
    # Balance the different modal responses of the two riverbanks.
    out /= out.std(axis=0)
    out *= .743 / np.max(np.abs(out))
    Path('demo').mkdir(exist_ok=True)
    write('demo/river.wav',SR,np.rint(out*32767).astype('<i2'))


if __name__ == '__main__':
    render()
