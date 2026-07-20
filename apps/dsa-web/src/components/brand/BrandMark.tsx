import type React from 'react';
import { cn } from '../../utils/cn';

type BrandMarkProps = {
  collapsed?: boolean;
  showWordmark?: boolean;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
  wordmarkClassName?: string;
};

const SIZE_MAP = {
  sm: 'h-8 w-8',
  md: 'h-9 w-9',
  lg: 'h-12 w-12',
} as const;

/** 如意金股品牌标记：icon + 可选中文词标。 */
export const BrandMark: React.FC<BrandMarkProps> = ({
  collapsed = false,
  showWordmark = true,
  size = 'md',
  className,
  wordmarkClassName,
}) => {
  const px = size === 'lg' ? 48 : size === 'sm' ? 32 : 36;

  return (
    <div className={cn('flex min-w-0 items-center gap-2', className)}>
      <img
        src="/brand/icon.svg"
        alt="如意金股"
        className={cn(
          SIZE_MAP[size],
          'shrink-0 rounded-[1rem] shadow-[0_12px_28px_var(--nav-brand-shadow)]',
        )}
        width={px}
        height={px}
      />
      {showWordmark && !collapsed ? (
        <div className={cn('min-w-0', wordmarkClassName)}>
          <p className="truncate font-semibold leading-none text-foreground">如意金股</p>
          <p className="mt-1 truncate text-[10px] leading-none text-secondary-text">
            RuyiDailyStockAnalysis
          </p>
        </div>
      ) : null}
    </div>
  );
};

export default BrandMark;
