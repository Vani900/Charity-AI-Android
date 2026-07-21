const ExcelJS = require('exceljs');
const path = require('path');
const WDIOReporter = require('@wdio/reporter').default;

class ExcelReporter extends WDIOReporter {
    constructor(options) {
        options = Object.assign(options, { stdout: true });
        super(options);
        this.workbook = new ExcelJS.Workbook();
        this.worksheet = this.workbook.addWorksheet('Test Execution Results');
        this.worksheet.columns = [
            { header: 'Test Suite', key: 'suite', width: 25 },
            { header: 'Test Case', key: 'test', width: 45 },
            { header: 'Status', key: 'status', width: 15 },
            { header: 'Duration (ms)', key: 'duration', width: 15 },
            { header: 'Error', key: 'error', width: 50 },
        ];
        
        // Styling header
        this.worksheet.getRow(1).font = { bold: true };
        this.worksheet.getRow(1).fill = {
            type: 'pattern',
            pattern: 'solid',
            fgColor: { argb: 'FFE0E0E0' }
        };
        this.results = [];
    }

    onTestPass(test) {
        this.results.push({
            suite: test.parent,
            test: test.title,
            status: 'Passed',
            duration: test._duration,
            error: ''
        });
    }

    onTestFail(test) {
        this.results.push({
            suite: test.parent,
            test: test.title,
            status: 'Failed',
            duration: test._duration,
            error: test.error ? test.error.message : 'Unknown Error'
        });
    }

    onTestSkip(test) {
        this.results.push({
            suite: test.parent,
            test: test.title,
            status: 'Skipped',
            duration: 0,
            error: ''
        });
    }

    async onRunnerEnd() {
        this.results.forEach(res => {
            const row = this.worksheet.addRow(res);
            if (res.status === 'Passed') row.getCell('status').font = { color: { argb: 'FF008000' } };
            if (res.status === 'Failed') row.getCell('status').font = { color: { argb: 'FFFF0000' } };
        });

        const outputPath = path.join(__dirname, 'CharityAI_Mobile_Test_Execution_Report.xlsx');
        await this.workbook.xlsx.writeFile(outputPath);
        console.log(`\nExcel report generated at: ${outputPath}`);
    }
}

module.exports = ExcelReporter;
