'use strict';

const vscode = require('vscode');
const {spawn} = require('child_process');
const {etkinlestir} = require('./istemci');

let durdur;
exports.activate = baglam => {
    durdur = etkinlestir(vscode, baglam, spawn);
};
exports.deactivate = () => durdur?.();
