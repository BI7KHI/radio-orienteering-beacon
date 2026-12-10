window.__ModuleLoader__.load({
  id: '@local/dsh-lceda-view',
  factory(require) {
    const React = require('react');
    const h = React.createElement;

    const ID = '@local/dsh-lceda-view';
    const KIND = 'lceda';
    const BASE = 'http://127.0.0.1:7799';
    const LIVE = 'http://127.0.0.1:7800';

    function Icon() {
      return h('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': true },
        h('rect', { x: 1.5, y: 2.5, width: 13, height: 11, rx: 1.5, fill: 'none', stroke: 'currentColor', strokeWidth: 1.2 }),
        h('path', { d: 'M4 11.5V7l3 2.4L10 5l2 3.2v3.3', fill: 'none', stroke: 'currentColor', strokeWidth: 1.2, strokeLinejoin: 'round' }));
    }

    const STATUS_COLOR = {
      running: '#3ecf8e', paused: '#f5a623', 'waiting-approval': '#f5a623',
      done: '#3ecf8e', error: '#ef5350', idle: '#8b97ad',
    };

    const chip = {
      flex: '0 0 auto', padding: '2px 7px', fontSize: 11, cursor: 'pointer',
      background: 'transparent', color: 'inherit',
      border: '1px solid rgba(127,127,127,.35)', borderRadius: 5,
    };

    function Panel() {
      const [state, setState] = React.useState(null);
      const [tick, setTick] = React.useState(0);
      const frame = React.useRef(null);

      React.useEffect(() => {
        let alive = true;
        const load = () => {
          fetch(BASE + '/state')
            .then((r) => r.json())
            .then((s) => { if (alive) setState(s); })
            .catch(() => {});
        };
        load();
        const t = setInterval(load, 5000);
        return () => { alive = false; clearInterval(t); };
      }, []);

      const status = (state && state.status) || 'idle';
      const color = STATUS_COLOR[status] || '#8b97ad';

      const header = h('div', {
        style: { display: 'flex', alignItems: 'center', gap: 6, padding: '6px 8px', fontSize: 12, borderBottom: '1px solid rgba(127,127,127,.25)' },
      },
        h('span', { style: { width: 8, height: 8, borderRadius: 4, background: color, flex: '0 0 auto' } }),
        h('span', { style: { overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', flex: 1 } },
          (state && state.project) || '嘉立创 EDA'),
        h('button', {
          title: '重新载入画面',
          onClick: () => { setTick(tick + 1); if (frame.current) frame.current.src = LIVE + '/native?t=' + Date.now(); },
          style: chip,
        }, '刷新'),
        h('button', {
          title: '在独立窗口打开',
          onClick: () => window.open(LIVE + '/native', '_blank', 'width=1400,height=900'),
          style: chip,
        }, '窗口')
      );

      return h('div', {
        style: { display: 'flex', flexDirection: 'column', height: '100%', minHeight: 320, color: 'inherit' },
      },
        header,
        h('iframe', {
          key: tick,
          ref: frame,
          src: LIVE + '/native?t=' + tick,
          title: 'LCEDA live editor',
          allow: 'clipboard-read; clipboard-write',
          style: { flex: 1, width: '100%', border: 'none', minHeight: 0, background: '#0b0f18' },
        })
      );
    }

    return {
      inject: ['slots', 'sidebarRightTabs'],
      apply(ctx) {
        const registerType = () => ctx.sidebarRightTabs.register({
          id: ID,
          kind: KIND,
          title: () => '嘉立创 EDA',
          guide: [{
            id: 'open',
            order: 65,
            title: () => '嘉立创 EDA 观察窗',
            description: () => '实时画面，可直接编辑原理图/PCB',
            icon: Icon,
          }],
        });
        if (typeof ctx.effect === 'function') ctx.effect(registerType, 'lceda-view: tab type');
        else registerType();

        const registerBody = () => ctx.slots.register({ name: 'sidebar.right.pane.tab', key: ID }, Panel);
        if (typeof ctx.effect === 'function') ctx.effect(registerBody, 'lceda-view: body');
        else ctx.slots.inject('sidebar.right.pane.tab', () => registerBody());
      },
    };
  },
});
