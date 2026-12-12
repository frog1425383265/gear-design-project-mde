function kr = reliability_factor(reliability)
% KR (YZ). Shigley Eq. (14-38).
    if reliability < 0.5 || reliability >= 1.0
        error('reliability must lie in [0.5, 1)');
    end
    if reliability < 0.99
        kr = 0.658 - 0.0759 * log(1.0 - reliability);
    else
        kr = 0.50 - 0.109 * log(1.0 - reliability);
    end
end
