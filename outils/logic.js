class Component extends DCLogic {
  constructor(p) {
    super(p);
    this.state = { mode: 'apres', model: 0, preset: 0, top: '7016', band: '9005', stripe: '9016', trumpet: '3020', artModel: 0, motif: 0, img: null };
  }
  renderVals() {
    const RAL = [
      { code: '9016', name: 'Blanc signalisation', hex: '#F1F0EA' },
      { code: '9010', name: 'Blanc pur', hex: '#EFEADB' },
      { code: '7035', name: 'Gris clair', hex: '#CBD0CC' },
      { code: '9006', name: 'Aluminium blanc', hex: '#A1A1A0' },
      { code: '7015', name: 'Gris ardoise', hex: '#51565C' },
      { code: '7016', name: 'Gris anthracite', hex: '#383E42' },
      { code: '9005', name: 'Noir foncé', hex: '#16171A' },
      { code: '3020', name: 'Rouge signalisation', hex: '#C1121C' },
      { code: '2008', name: 'Orange rouge clair', hex: '#F06A23' },
      { code: '1023', name: 'Jaune signalisation', hex: '#F2B400' },
      { code: '1011', name: 'Beige brun', hex: '#AF8A54' },
      { code: '6009', name: 'Vert sapin', hex: '#2C3A2F' },
      { code: '5011', name: 'Bleu acier', hex: '#1F2E40' },
      { code: '5024', name: 'Bleu pastel', hex: '#5D9BC0' }
    ];
    const byCode = {};
    RAL.forEach((r) => { byCode[r.code] = r; });
    const MODELS = [
      { name: 'TSD carénée', desc: 'Gare « capsule » à grande carène (Omega, Satellit, UNI)' },
      { name: 'TSF compacte', desc: 'Mât unique et tête compacte (Colibri, Unifix)' },
      { name: 'TSF à poulie apparente', desc: 'Charpente, auvent et grande poulie (Alpha, Delta)' }
    ];
    const PRESETS = [
      { name: 'Anthracite et rouge', top: '7016', band: '9005', stripe: '9016', trumpet: '3020' },
      { name: 'Blanc glacier et bleu nuit', top: '9016', band: '5011', stripe: '5024', trumpet: '5011' },
      { name: 'Vert forêt et mélèze', top: '6009', band: '7016', stripe: '1011', trumpet: '1011' },
      { name: 'Gris acier et orange balise', top: '7015', band: '7016', stripe: '2008', trumpet: '2008' }
    ];
    const PARTS = [
      { key: 'top', label: 'Partie supérieure' },
      { key: 'band', label: 'Partie inférieure' },
      { key: 'stripe', label: 'Liseré' },
      { key: 'trumpet', label: 'Trompettes et guides' }
    ];
    const PILLAR = '#D9D9D4';
    const BEFORE = { top: '#E2DDD0', band: '#7A6A5A', stripe: '#CFC8B8', trumpet: '#8A8F93', pillar: '#A9A498' };
    const s = this.state;
    const col = { top: byCode[s.top].hex, band: byCode[s.band].hex, stripe: byCode[s.stripe].hex, trumpet: byCode[s.trumpet].hex, pillar: PILLAR };
    const on = 'padding: 10px 20px; min-height: 44px; border-radius: 4px; font-size: 15px; font-weight: 600; cursor: pointer; background: #F4F3EF; color: #1B1E21; border: 1px solid #F4F3EF';
    const off = 'padding: 10px 20px; min-height: 44px; border-radius: 4px; font-size: 15px; font-weight: 600; cursor: pointer; background: transparent; color: #F4F3EF; border: 1px solid #6B7176';
    const card = (sel) => 'border-radius: 6px; cursor: pointer; font-family: Inter, sans-serif; color: #1B1E21; text-align: left; background: ' + (sel ? '#F4F3EF' : '#FFFFFF') + '; border: 2px solid ' + (sel ? '#C8102E' : '#DADDE0');
    const models = MODELS.map((m, i) => ({ ...m,
      pick: () => this.setState({ model: i }),
      style: 'display: flex; flex-direction: column; gap: 4px; padding: 12px 14px; min-height: 56px; ' + card(i === s.model)
    }));
    const presets = PRESETS.map((p, i) => ({ name: p.name,
      c1: byCode[p.top].hex, c2: byCode[p.band].hex, c3: byCode[p.stripe].hex, c4: byCode[p.trumpet].hex,
      pick: () => this.setState({ preset: i, top: p.top, band: p.band, stripe: p.stripe, trumpet: p.trumpet, mode: 'apres' }),
      style: 'display: flex; gap: 12px; align-items: center; padding: 10px 14px; min-height: 48px; ' + card(i === s.preset)
    }));
    const parts = PARTS.map((part) => ({
      label: part.label,
      current: 'RAL ' + s[part.key] + ' · ' + byCode[s[part.key]].name,
      swatches: RAL.map((r) => ({
        title: 'RAL ' + r.code + ' ' + r.name,
        pick: () => this.setState({ [part.key]: r.code, preset: -1, mode: 'apres' }),
        style: 'width: 30px; height: 30px; padding: 0; border-radius: 4px; cursor: pointer; background: ' + r.hex + '; border: 1px solid #B9BEC2; box-shadow: ' + (s[part.key] === r.code ? '0 0 0 2px #FFFFFF, 0 0 0 4px #C8102E' : 'none')
      }))
    }));
    const MOTIFS = ['Ronds', 'Formes organiques', 'Vagues', 'Galets'];
    const BOXES = [{ x: 60, y: 80, w: 480, h: 128 }, { x: 170, y: 86, w: 260, h: 95 }, { x: 124, y: 66, w: 352, h: 56 }];
    const pill = (sel) => 'padding: 10px 16px; min-height: 44px; border-radius: 4px; font-size: 15px; font-weight: 600; cursor: pointer; font-family: Inter, sans-serif; text-align: left; background: ' + (sel ? '#F4F3EF' : 'transparent') + '; color: ' + (sel ? '#1B1E21' : '#F4F3EF') + '; border: 1px solid ' + (sel ? '#F4F3EF' : '#6B7176');
    const artModels = MODELS.map((m, i) => ({ name: m.name, pick: () => this.setState({ artModel: i }), style: pill(i === s.artModel) }));
    const motifs = MOTIFS.map((name, i) => ({ name, pick: () => this.setState({ motif: i }), style: pill(i === s.motif) }));
    const hasImg = s.motif === -1 && !!s.img;
    const onFile = (e) => {
      const f = e.target.files && e.target.files[0];
      if (!f) return;
      const rd = new FileReader();
      rd.onload = () => this.setState({ img: rd.result, motif: -1 });
      rd.readAsDataURL(f);
    };
    const summary = PARTS.map((part) => part.label + ' RAL ' + s[part.key]).join(' · ');
    return {
      models, presets, parts, col, summary,
      artModels, motifs, onFile, hasImg,
      artImg: s.img || '',
      artModel: s.artModel,
      art0: s.artModel === 0, art1: s.artModel === 1, art2: s.artModel === 2,
      showMotif0: s.motif === 0, showMotif1: s.motif === 1, showMotif2: s.motif === 2, showMotif3: s.motif === 3,
      imgBox: BOXES[s.artModel],
      motifTf: (() => { const b = BOXES[s.artModel]; const k = Math.max(b.w / 500, b.h / 170); return 'translate(' + (b.x + b.w / 2 - 300 * k).toFixed(1) + ' ' + (b.y + b.h / 2 - 140 * k).toFixed(1) + ') scale(' + k.toFixed(3) + ')'; })(),
      artLabel: 'Gare d\'artiste : ' + MODELS[s.artModel].name + ', ' + (hasImg ? 'votre image' : MOTIFS[Math.max(s.motif, 0)]),
      modelName: MODELS[s.model].name,
      isCapsule: s.model === 0,
      isCompacte: s.model === 1,
      isPoulie: s.model === 2,
      previewLabel: 'Simulation de mise en couleur : ' + MODELS[s.model].name + ', ' + summary,
      c: s.mode === 'avant' ? BEFORE : col,
      showBefore: s.mode === 'avant',
      modeLabel: s.mode === 'avant' ? 'avant rénovation' : 'après rénovation',
      setAvant: () => this.setState({ mode: 'avant' }),
      setApres: () => this.setState({ mode: 'apres' }),
      avantStyle: s.mode === 'avant' ? on : off,
      apresStyle: s.mode === 'apres' ? on : off
    };
  }
}
