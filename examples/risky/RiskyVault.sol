pragma solidity ^0.7.6;

contract RiskyVault {
    address public owner;
    mapping(address => bool) public blacklist;
    bool public paused;

    modifier onlyOwner() {
        require(tx.origin == owner, "not owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function pause() external onlyOwner {
        paused = true;
    }

    function setBlacklist(address account, bool value) external onlyOwner {
        blacklist[account] = value;
    }

    function upgradeTo(address implementation, bytes calldata data) external onlyOwner {
        implementation.delegatecall(data);
    }

    function destroy() external onlyOwner {
        selfdestruct(payable(msg.sender));
    }

    function emergencyExecute(address target, bytes calldata data) external payable onlyOwner {
        require(block.timestamp > 0, "time");
        assembly {
            let ignored := 0
            ignored := ignored
        }
        target.call{value: msg.value}(data);
    }
}
