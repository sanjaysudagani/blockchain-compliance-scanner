// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract SafeTreasury {
    address public owner;
    mapping(address => bool) public approvedRecipients;

    event OwnershipTransferred(address indexed previousOwner, address indexed newOwner);
    event RecipientApproved(address indexed recipient, bool approved);
    event Withdrawal(address indexed recipient, uint256 amount);

    modifier onlyOwner() {
        require(msg.sender == owner, "only owner");
        _;
    }

    constructor(address owner_) {
        require(owner_ != address(0), "invalid owner");
        owner = owner_;
        emit OwnershipTransferred(address(0), owner_);
    }

    receive() external payable {}

    function setApprovedRecipient(address recipient, bool approved) external onlyOwner {
        require(recipient != address(0), "invalid recipient");
        approvedRecipients[recipient] = approved;
        emit RecipientApproved(recipient, approved);
    }

    function transferOwnership(address newOwner) external onlyOwner {
        require(newOwner != address(0), "invalid owner");
        emit OwnershipTransferred(owner, newOwner);
        owner = newOwner;
    }

    function withdraw(address payable recipient, uint256 amount) external onlyOwner {
        require(approvedRecipients[recipient], "recipient not approved");
        require(amount <= address(this).balance, "insufficient balance");
        recipient.transfer(amount);
        emit Withdrawal(recipient, amount);
    }
}
