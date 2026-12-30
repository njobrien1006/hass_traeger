import { describe, it, expect, vi } from 'vitest';
import { TraegerSStrategy, TraegerDStrategy, TraegerVStrategy } from '../../../custom_components/traeger/www/traeger-strat.js';
import { mockEntities, mockDevices } from './traeger.mock.js';

const mockHass = {
    callWS: vi.fn().mockImplementation((msg) => {
    console.log('Mock callWS called with:', msg);
    if (msg.type === 'config/entity_registry/list') {
        return Promise.resolve(mockEntities);
    } else if (msg.type === 'config/device_registry/list') {
        return Promise.resolve(mockDevices);
    }
    return Promise.resolve({});
    }),
};

describe('TraegerSStrategy', () => {
  it('Generate a Section Strategy All Devices', async () => {
    const config = await TraegerSStrategy.generate({
        type: 'custom:traeger',
        devices: []
    }, mockHass);

    console.log('Generated config cards length: ', config.cards.length);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerSStrategy', () => {
  it('Generate a Section Strategy Dev1', async () => {
    const config = await TraegerSStrategy.generate({
        type: 'custom:traeger',
        devices: ['device_id1']
    }, mockHass);

    console.log('Generated config cards length: ', config.cards.length);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerSStrategy', () => {
  it('Generate a Section Strategy Dev1 with cust recp', async () => {
    const config = await TraegerSStrategy.generate({
      type: 'custom:traeger',
      devices: ['device_id1'],
      'Traeger Cycle Override': [
        {
          name: "BBQ Sweet Pepper",
          icon: "mdi:chili-mild",
          steps: [
            {
              keepwarm: 0,
              probe_set_temp: 0,
              set_temp: 225,
              smoke: 1,
              step_num: 1,
              time_set: 8100,
              use_timer: 1
            }
          ]
        }
      ],
      'HA Cycle Override': [
        {
          name: "F.Lasagna",
          icon: "mdi:pasta",
          steps: [
            {
              set_temp: 225,
              act_temp_adv: 220,
            }
          ]
        }
      ]
    }, mockHass);

    console.log('Generated config cards length: ', config.cards.length);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerSStrategy', () => {
  it('Generate a Section Strategy Dev2', async () => {
    const config = await TraegerSStrategy.generate({
        type: 'custom:traeger',
        devices: ['device_id2']
    }, mockHass);

    console.log('Generated config cards length: ', config.cards.length);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerDStrategy', () => {
  it('Generate a Dashboard Strategy All Devices', async () => {
    const config = await TraegerDStrategy.generate({
        type: 'custom:traeger',
        devices: []
    }, mockHass);

    console.log('Generated config views length: ', config.views.length);
    expect(config.views).toHaveLength(2);
    for (let i = 0; i < config.views.length; ++i) {
      expect(config.views[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerDStrategy', () => {
  it('Generate a Dashboard Strategy Dev1', async () => {
    const config = await TraegerDStrategy.generate({
        type: 'custom:traeger',
        devices: ['device_id1']
    }, mockHass);

    console.log('Generated config views length: ', config.views.length);
    expect(config.views).toHaveLength(1);
    for (let i = 0; i < config.views.length; ++i) {
      expect(config.views[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerDStrategy', () => {
  it('Generate a Dashboard Strategy Dev2', async () => {
    const config = await TraegerDStrategy.generate({
        type: 'custom:traeger',
        devices: ['device_id2']
    }, mockHass);

    console.log('Generated config views length: ', config.views.length);
    expect(config.views).toHaveLength(1);
    for (let i = 0; i < config.views.length; ++i) {
      expect(config.views[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerVStrategy', () => {
  it('Generate a View Strategy All', async () => {
    const config = await TraegerVStrategy.generate({
        type: 'custom:traeger-strat',
    }, mockHass);

    console.log('Generated config views length: ', config.cards.length);
    expect(config.cards).toHaveLength(15);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});
