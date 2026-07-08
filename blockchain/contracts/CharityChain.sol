// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title CharityChain
 * @dev Immutable, tamper-proof donation record keeping on Ethereum blockchain.
 *      Stores donation records with donor/NGO hashes for privacy.
 */
contract CharityChain is Ownable {

    // ── Enums ────────────────────────────────────────────────────────────────
    enum DonationStatus {
        Pending,
        Accepted,
        PickupScheduled,
        PickedUp,
        InTransit,
        Delivered,
        Verified,
        Rejected,
        Cancelled
    }

    // ── Structs ──────────────────────────────────────────────────────────────
    struct DonationRecord {
        uint256 donationId;
        bytes32 donorHash;       // SHA-256 hash of donor ID for privacy
        bytes32 ngoHash;         // SHA-256 hash of NGO ID for privacy
        uint256 timestamp;
        DonationStatus status;
        string resourceType;
        bool exists;
    }

    // ── State Variables ──────────────────────────────────────────────────────
    mapping(uint256 => DonationRecord) private donations;
    mapping(uint256 => uint256[]) private donorDonations;   // donor index -> donation IDs
    mapping(uint256 => uint256[]) private ngoDonations;     // ngo index -> donation IDs
    uint256 public totalDonations;

    // ── Events ───────────────────────────────────────────────────────────────
    event DonationCreated(
        uint256 indexed donationId,
        bytes32 donorHash,
        bytes32 ngoHash,
        string resourceType,
        uint256 timestamp
    );

    event DonationStatusUpdated(
        uint256 indexed donationId,
        DonationStatus oldStatus,
        DonationStatus newStatus,
        uint256 timestamp
    );

    event DonationVerified(
        uint256 indexed donationId,
        uint256 timestamp
    );

    // ── Constructor ──────────────────────────────────────────────────────────
    constructor() Ownable(msg.sender) {}

    // ── Functions ─────────────────────────────────────────────────────────────

    /**
     * @dev Create a new donation record on the blockchain.
     * @param donationId Unique ID from the backend database.
     * @param donorHash SHA-256 hash of donor's user ID (privacy preserving).
     * @param ngoHash SHA-256 hash of NGO's ID (privacy preserving).
     * @param resourceType Type of resource being donated.
     */
    function createDonation(
        uint256 donationId,
        bytes32 donorHash,
        bytes32 ngoHash,
        string calldata resourceType
    ) external onlyOwner {
        require(!donations[donationId].exists, "Donation already recorded");

        donations[donationId] = DonationRecord({
            donationId: donationId,
            donorHash: donorHash,
            ngoHash: ngoHash,
            timestamp: block.timestamp,
            status: DonationStatus.Pending,
            resourceType: resourceType,
            exists: true
        });

        totalDonations++;

        emit DonationCreated(donationId, donorHash, ngoHash, resourceType, block.timestamp);
    }

    /**
     * @dev Update the status of an existing donation.
     */
    function updateDonationStatus(
        uint256 donationId,
        DonationStatus newStatus
    ) external onlyOwner {
        require(donations[donationId].exists, "Donation not found");

        DonationStatus oldStatus = donations[donationId].status;
        donations[donationId].status = newStatus;

        emit DonationStatusUpdated(donationId, oldStatus, newStatus, block.timestamp);

        if (newStatus == DonationStatus.Verified) {
            emit DonationVerified(donationId, block.timestamp);
        }
    }

    /**
     * @dev Retrieve a donation record by ID.
     */
    function getDonation(uint256 donationId) external view returns (
        uint256 id,
        bytes32 donorHash,
        bytes32 ngoHash,
        uint256 timestamp,
        uint8 status,
        string memory resourceType
    ) {
        require(donations[donationId].exists, "Donation not found");
        DonationRecord storage d = donations[donationId];
        return (
            d.donationId,
            d.donorHash,
            d.ngoHash,
            d.timestamp,
            uint8(d.status),
            d.resourceType
        );
    }

    /**
     * @dev Check if a donation record exists on-chain.
     */
    function donationExists(uint256 donationId) external view returns (bool) {
        return donations[donationId].exists;
    }

    /**
     * @dev Get status of a donation.
     */
    function getDonationStatus(uint256 donationId) external view returns (DonationStatus) {
        require(donations[donationId].exists, "Donation not found");
        return donations[donationId].status;
    }

    /**
     * @dev Get total number of donations recorded on-chain.
     */
    function getTotalDonations() external view returns (uint256) {
        return totalDonations;
    }
}
