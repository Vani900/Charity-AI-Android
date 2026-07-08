const { ethers } = require("hardhat");

async function main() {
  const [deployer] = await ethers.getSigners();
  console.log("Deploying CharityChain contract with account:", deployer.address);
  console.log("Account balance:", (await deployer.provider.getBalance(deployer.address)).toString());

  const CharityChain = await ethers.getContractFactory("CharityChain");
  const contract = await CharityChain.deploy();
  await contract.waitForDeployment();

  const address = await contract.getAddress();
  console.log("\n✅ CharityChain deployed to:", address);
  console.log("📋 Add this to your .env file:");
  console.log(`CONTRACT_ADDRESS=${address}`);
  console.log("\n🔍 Verify on Etherscan:");
  console.log(`npx hardhat verify --network sepolia ${address}`);

  // Save deployment info
  const fs = require("fs");
  const deployInfo = {
    contractAddress: address,
    deployer: deployer.address,
    network: hre.network.name,
    deployedAt: new Date().toISOString(),
  };
  fs.writeFileSync(
    "./deployment.json",
    JSON.stringify(deployInfo, null, 2)
  );
  console.log("\n💾 Deployment info saved to deployment.json");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
