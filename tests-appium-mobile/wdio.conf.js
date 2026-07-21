exports.config = {
    runner: 'local',
    port: 4723,
    path: '/wd/hub',
    specs: [
        './test_cases/**/*.js'
    ],
    exclude: [
    ],
    maxInstances: 1,
    capabilities: [{
        platformName: 'Android',
        'appium:deviceName': 'Android Emulator',
        'appium:platformVersion': '11.0',
        'appium:automationName': 'UiAutomator2',
        'appium:app': '../mobile/android/app/build/outputs/apk/release/app-release.apk',
        'appium:appPackage': 'com.charityai.app',
        'appium:appActivity': '.MainActivity',
        'appium:noReset': false,
        'appium:fullReset': true
    }],
    logLevel: 'info',
    bail: 0,
    baseUrl: 'http://localhost',
    waitforTimeout: 10000,
    connectionRetryTimeout: 120000,
    connectionRetryCount: 3,
    services: ['appium'],
    framework: 'mocha',
    reporters: ['spec', require('./reporter.js')],
    mochaOpts: {
        ui: 'bdd',
        timeout: 60000
    },
}
