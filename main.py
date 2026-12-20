import assumption_tests
import bayesian
import comparison
import eda
import non_parametric
import one_way_anova
import spearman
import two_way_anova
from data_utils import standalone


def run(data):
    for module in (eda, assumption_tests, one_way_anova, two_way_anova,
                   non_parametric, spearman, bayesian, comparison):
        print(f"\n--- {module.__name__}.py ---")
        module.run(data)


if __name__ == "__main__":
    standalone(run)
