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
    expect(config.cards).toHaveLength(14);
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
    expect(config.cards).toHaveLength(7);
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
    expect(config.cards).toHaveLength(7);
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
