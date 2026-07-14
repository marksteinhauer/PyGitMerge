"""
Tests for GitWrapper.
"""

from pathlib import Path

import pytest

from pygitmerge.core.exceptions import BranchAlreadyExistsError, BranchNotFoundError, RepositoryNotFoundError
from pygitmerge.core.git_wrapper import GitWrapper


def test_git_wrapper_init_nonexistent_repo(temp_dir: Path):
    """Test GitWrapper initialization with non-existent repository."""
    non_existent = temp_dir / "does_not_exist"
    with pytest.raises(RepositoryNotFoundError):
        GitWrapper(non_existent)


def test_git_wrapper_init_valid_repo(mock_repo: Path):
    """Test GitWrapper initialization with valid repository."""
    wrapper = GitWrapper(mock_repo)
    assert wrapper.repo_path == mock_repo


def test_is_bare(mock_repo: Path):
    """Test is_bare method."""
    wrapper = GitWrapper(mock_repo)
    assert not wrapper.is_bare()


def test_get_head(mock_repo: Path):
    """Test get_head method."""
    wrapper = GitWrapper(mock_repo)
    head = wrapper.get_head()

    assert head is not None
    assert head.name == "main"
    assert head.is_head
    assert not head.is_remote


def test_list_branches(mock_repo_with_branches: Path):
    """Test list_branches method."""
    wrapper = GitWrapper(mock_repo_with_branches)
    branches = wrapper.list_branches(local=True, remote=False)

    assert len(branches) >= 2
    branch_names = [b.name for b in branches]
    assert "main" in branch_names
    assert "feature" in branch_names


def test_create_branch(mock_repo: Path):
    """Test create_branch method."""
    wrapper = GitWrapper(mock_repo)
    branch = wrapper.create_branch("new-feature")

    assert branch.name == "new-feature"
    assert not branch.is_head
    assert not branch.is_remote

    # Verify branch exists
    branches = wrapper.list_branches()
    branch_names = [b.name for b in branches]
    assert "new-feature" in branch_names


def test_create_branch_already_exists(mock_repo: Path):
    """Test creating branch that already exists."""
    wrapper = GitWrapper(mock_repo)
    wrapper.create_branch("test-branch")

    with pytest.raises(BranchAlreadyExistsError):
        wrapper.create_branch("test-branch")


def test_delete_branch(mock_repo_with_branches: Path):
    """Test delete_branch method."""
    wrapper = GitWrapper(mock_repo_with_branches)

    # Verify feature branch exists
    branches = wrapper.list_branches()
    assert "feature" in [b.name for b in branches]

    # Delete it
    wrapper.delete_branch("feature")

    # Verify it's gone
    branches = wrapper.list_branches()
    assert "feature" not in [b.name for b in branches]


def test_delete_nonexistent_branch(mock_repo: Path):
    """Test deleting non-existent branch."""
    wrapper = GitWrapper(mock_repo)

    with pytest.raises(BranchNotFoundError):
        wrapper.delete_branch("does-not-exist")


def test_checkout_branch(mock_repo_with_branches: Path):
    """Test checkout_branch method."""
    wrapper = GitWrapper(mock_repo_with_branches)

    # Checkout feature branch
    wrapper.checkout_branch("feature")

    # Verify HEAD points to feature
    head = wrapper.get_head()
    assert head is not None
    assert head.name == "feature"


def test_list_commits(mock_repo: Path):
    """Test list_commits method."""
    wrapper = GitWrapper(mock_repo)
    commits = wrapper.list_commits(limit=10)

    assert len(commits) >= 1
    assert commits[0].message == "Initial commit"
    assert commits[0].author.name == "Test User"


def test_get_commit(mock_repo: Path):
    """Test get_commit method."""
    wrapper = GitWrapper(mock_repo)

    # Get first commit SHA
    commits = wrapper.list_commits(limit=1)
    sha = commits[0].sha

    # Get commit by SHA
    commit = wrapper.get_commit(sha)
    assert commit.sha == sha
    assert commit.message == "Initial commit"


def test_get_repository_info(mock_repo: Path):
    """Test get_repository_info method."""
    wrapper = GitWrapper(mock_repo)
    repo_info = wrapper.get_repository_info()

    assert repo_info.path == mock_repo
    assert repo_info.name == "test_repo"
    assert not repo_info.is_bare
    assert not repo_info.head_detached
    assert repo_info.current_branch is not None
    assert repo_info.current_branch.name == "main"
