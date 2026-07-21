describe('UI/UX Appium Test Suite', () => {
    it('TC-UI-001: Should display splash screen on app launch', async () => {
        const splashLogo = await $('~splashLogo');
        await expect(splashLogo).toExist();
    });

    it('TC-UI-002: Should transition to onboarding screen after splash', async () => {
        const onboardingTitle = await $('~onboardingTitle');
        await onboardingTitle.waitForExist({ timeout: 5000 });
        await expect(onboardingTitle).toHaveText('Welcome to CharityAI');
    });

    it('TC-UI-003: Login button should be visible and clickable', async () => {
        const loginBtn = await $('~loginButton');
        await expect(loginBtn).toBeDisplayed();
        await expect(loginBtn).toBeClickable();
    });
});
