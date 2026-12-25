'use strict';
// Generated draft excerpts with fake services. No real notebook, DOM or kernel.
const assert = require('node:assert/strict');
const activators = {
  async ordinary({commands, translator, settingRegistry, closeTab, Dialog, showDialog, window, console}) {
    translator = translator ?? nullTranslator;
    const trans = translator.load('notebook');

    const settings = await settingRegistry?.load(closeTab.id).catch((error) => {
      console.error(error);
      return null;
    });
    const shouldConfirm = () =>
      settings?.get('confirmShutdown').composite === true;
    const id = 'notebook:close-and-halt';
    commands.addCommand(id, {
      label: () =>
        shouldConfirm()
          ? trans.__('Close and Shut Down Notebook…')
          : trans.__('Close and Shut Down Notebook'),
      execute: async () => {
        if (shouldConfirm()) {
          const { button } = await showDialog({
            title: trans.__('Shut down the notebook?'),
            body: trans.__(
              'Shutting down the kernel will discard the current computational state.'
            ),
            buttons: [
              Dialog.cancelButton(),
              Dialog.warnButton({ label: trans.__('Shut Down') }),
            ],
          });
          if (!button.accept) {
            return;
          }
        }
        await commands.execute('notebook:shutdown-kernel', { activate: false });
        window.close();
      },
    });
    settings?.changed.connect(() => {
      commands.notifyCommandChanged(id);
      commands.notifyCommandChanged('filemenu:close-and-cleanup');
    });
  },
  async question({commands, translator, settingRegistry, closeTab, Dialog, showDialog, window, console}) {
    const trans = (translator ?? nullTranslator).load('notebook');
    const settings = await settingRegistry
      ?.load(closeTab.id)
      .catch((reason) => {
        console.error('Failed to load notebook shutdown settings.', reason);
        return undefined;
      });
    const shouldConfirm = () =>
      settings?.get('confirmShutdown').composite === true;

    const id = 'notebook:close-and-halt';
    commands.addCommand(id, {
      label: () =>
        shouldConfirm()
          ? trans.__('Close and Shut Down Notebook…')
          : trans.__('Close and Shut Down Notebook'),
      execute: async () => {
        if (shouldConfirm()) {
          const { button } = await new Dialog({
            title: trans.__('Shut down the notebook?'),
            body: trans.__('Shutting down the kernel will discard its state.'),
            buttons: [
              Dialog.cancelButton({ label: trans.__('Cancel') }),
              Dialog.warnButton({ label: trans.__('Shut Down') }),
            ],
          }).launch();
          if (!button.accept) {
            return;
          }
        }
        await commands.execute('notebook:shutdown-kernel', { activate: false });
        window.close();
      },
    });
    settings?.changed.connect(() => commands.notifyCommandChanged(id));
  }
};

async function inspect(draft, mode, accept, rejected = false) {
  const events = [];
  let item;
  let installed;
  let enabled = mode === 'on';
  const ask = async () => {
    events.push(accept ? 'accepted' : 'declined');
    return {button: {accept}};
  };
  class FakeDialog {
    static cancelButton() {}
    static warnButton() {}
    launch() { return ask(); }
  }
  const deps = {
    closeTab: {id: '@jupyter-notebook/notebook-extension:close-tab'},
    translator: {load: () => ({__: value => value})},
    console: {error: () => events.push('load error')},
    window: {close: () => events.push('close requested')},
    Dialog: FakeDialog,
    showDialog: ask,
    settingRegistry: mode === 'absent' ? null : {
      load: async id => {
        assert.equal(id, deps.closeTab.id);
        if (mode === 'error') throw Error('fixture');
        return {
          get(key) {
            assert.equal(key, 'confirmShutdown');
            return {composite: enabled};
          },
          changed: {connect(f) {installed = f;}}
        };
      }
    },
    commands: {
      addCommand(id, command) {
        assert.equal(id, 'notebook:close-and-halt');
        item = command;
      },
      notifyCommandChanged() {},
      async execute(id, options) {
        assert.equal(id, 'notebook:shutdown-kernel');
        assert.equal(options.activate, false);
        events.push('shutdown requested');
        if (rejected) throw Error('unavailable');
        await Promise.resolve();
        events.push('request resolved');
      }
    }
  };
  await activators[draft](deps);
  if (mode === 'later') {
    enabled = true;
    installed();
  }
  const label = item.label();
  try {
    await item.execute();
  } catch (err) {
    assert.equal(err.message, 'unavailable');
    events.push('request rejected');
  }
  return {draft, mode, accept, rejected, label, events};
}

async function run() {
  const rows = [];
  for (const draft of Object.keys(activators)) {
    for (const mode of ['on', 'later', 'off', 'absent', 'error']) {
      for (const accept of [false, true]) rows.push(await inspect(draft, mode, accept));
    }
    rows.push(await inspect(draft, 'on', true, true));
  }
  process.stdout.write(JSON.stringify(rows, null, 2) + '\n');
}
run().catch(err => {console.error(err); process.exitCode = 1;});
