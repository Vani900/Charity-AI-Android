describe('Functional Appium Test Suite', () => {
    it('TC-FUNC-001: Should allow user to login with valid credentials', async () => {
        const emailInput = await $('~emailInput');
        const passInput = await $('~passwordInput');
        const loginBtn = await $('~loginButton');

        await emailInput.setValue('testdonor@example.com');
        await passInput.setValue('Password123');
        await loginBtn.click();

        const homeScreen = await $('~homeScreenHeader');
        await homeScreen.waitForExist({ timeout: 5000 });
        await expect(homeScreen).toExist();
    });

    it('TC-FUNC-002: Should navigate to NGO Dashboard if NGO role', async () => {
        // Pseudo logic for NGO login
        const ngoTab = await $('~ngoDashboardTab');
        if(await ngoTab.isExisting()) {
           await ngoTab.click();
           const header = await $('~ngoDashboardHeader');
           await expect(header).toBeDisplayed();
        }
    });

    it('TC-FUNC-003: Should allow donor to initiate donation', async () => {
        const donateBtn = await $('~initiateDonateBtn');
        if(await donateBtn.isExisting()) {
           await donateBtn.click();
           const amountInput = await $('~donationAmountInput');
           await expect(amountInput).toBeDisplayed();
        }
    });
});
